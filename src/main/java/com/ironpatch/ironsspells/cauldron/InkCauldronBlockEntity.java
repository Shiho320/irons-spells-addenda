package com.ironpatch.ironsspells.cauldron;

import com.ironpatch.ironsspells.registry.ModMachines;
import java.util.UUID;
import java.util.stream.IntStream;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.HolderLookup;
import net.minecraft.core.NonNullList;
import net.minecraft.core.component.DataComponentMap;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.Container;
import net.minecraft.world.ContainerHelper;
import net.minecraft.world.Containers;
import net.minecraft.world.WorldlyContainer;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.ContainerData;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.alchemy.PotionContents;
import net.minecraft.world.item.alchemy.Potions;
import net.minecraft.world.item.component.CustomData;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.entity.BaseContainerBlockEntity;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.neoforged.neoforge.fluids.FluidStack;
import net.neoforged.neoforge.fluids.capability.IFluidHandler;
import net.neoforged.neoforge.fluids.capability.templates.FluidTank;
import net.neoforged.neoforge.items.IItemHandler;
import net.neoforged.neoforge.items.wrapper.SidedInvWrapper;

import static com.ironpatch.ironsspells.cauldron.CauldronFluids.BOTTLE;
import static com.ironpatch.ironsspells.cauldron.CauldronFluids.room;
import static com.ironpatch.ironsspells.cauldron.CauldronFluids.tier;
import static com.ironpatch.ironsspells.cauldron.InkCauldronMenu.FIRST_PRODUCT;
import static com.ironpatch.ironsspells.cauldron.InkCauldronMenu.GLASS;
import static com.ironpatch.ironsspells.cauldron.InkCauldronMenu.INPUT_SLOTS;
import static com.ironpatch.ironsspells.cauldron.InkCauldronMenu.MACHINE_SLOTS;
import static net.neoforged.neoforge.fluids.capability.IFluidHandler.FluidAction.EXECUTE;

public final class InkCauldronBlockEntity extends BaseContainerBlockEntity implements WorldlyContainer {
    private static final int[] SLOTS = IntStream.range(0, MACHINE_SLOTS).toArray();

    private NonNullList<ItemStack> items = NonNullList.withSize(MACHINE_SLOTS, ItemStack.EMPTY);
    private final IItemHandler itemPort = new SidedInvWrapper(this, Direction.UP);
    private final CauldronFluids fluids = new CauldronFluids(this::setChanged, this::intakeSpace);
    private final InkBatches batches = new InkBatches();
    private final UUID[] bucketOwners = new UUID[INPUT_SLOTS];
    private boolean washing;
    private boolean paused;
    private int target = -1;

    public InkCauldronBlockEntity(BlockPos pos, BlockState state) {
        super(ModMachines.CAULDRON_ENTITY.get(), pos, state);
    }

    public void tick(ServerLevel server, boolean powered) {
        paused = powered;
        fluids.updateCapacity();
        boolean changed = washing ? takeWater(server) : processInk(server);
        if (washing && !paused) {
            changed |= wash(server, server.random);
        }
        if (!fluids.intermediate) {
            changed |= bottle(server, fluids.output, false);
        }
        if (changed) {
            setChanged();
        }
    }

    private boolean processInk(ServerLevel server) {
        if (target < 0) {
            // Without a target the input tank can still be filled in advance.
            for (int slot = 0; slot < INPUT_SLOTS; slot++) {
                int grade = InkRecipes.tier(getItem(slot));
                if (grade >= 0 && room(fluids.input, grade) >= BOTTLE) {
                    int bottles = Math.min(availableBottles(grade), room(fluids.input, grade) / BOTTLE);
                    pourInk(grade, bottles);
                    return bottles > 0;
                }
            }
            return false;
        }

        boolean changed = !paused && recirculateFullStage(server);
        UpgradePlan plan = selectUpgradePlan(server);
        if (plan == null) {
            if (!paused) {
                changed |= stopBatches();
            }
            return changed;
        }
        if (plan.pourNow() > 0) {
            pourInk(plan.grade(), plan.pourNow());
            changed = true;
        }
        if (paused) {
            return changed;
        }
        if (intermediateAmount(plan.grade()) > 0) {
            // The selected recipe fits, even if there is not enough for the whole chain.
            transferIntermediate();
        }
        brew(server, plan);
        return true;
    }

    private int availableBottles(int grade) {
        int limit = glassSpace();
        int bottles = 0;
        for (int slot = 0; slot < INPUT_SLOTS && bottles < limit; slot++) {
            ItemStack stack = getItem(slot);
            if (InkRecipes.tier(stack) == grade) {
                bottles += stack.getCount();
            }
        }
        return Math.min(bottles, limit);
    }

    private void pourInk(int grade, int bottles) {
        if (bottles == 0) {
            return;
        }
        fluids.input.fill(new FluidStack(InkRecipes.fluid(grade), bottles * BOTTLE), EXECUTE);
        openBottles(grade, bottles);
    }

    private void openBottles(int grade, int bottles) {
        fluids.pipeTier = -1;
        addGlass(bottles);
        for (int slot = 0; slot < INPUT_SLOTS && bottles > 0; slot++) {
            if (InkRecipes.tier(getItem(slot)) == grade) {
                bottles -= removeItem(slot, bottles).getCount();
            }
        }
    }

    private int intakeSpace(int grade) {
        int space = room(fluids.input, grade);
        if (space <= 0 || level == null || washing || grade >= target) {
            return space;
        }
        int reserved = intermediateAmount(grade);
        int stored = fluids.input.getFluidAmount() + reserved;
        space = Math.max(0, space - reserved);
        // Pipe input can arrive before any reagents. Prefer the running route,
        // then a stocked one, then any reachable route for staging.
        int fallback = -1;
        int stocked = -1;
        ResourceLocation active = batches.recipeId();
        for (var recipe : InkRecipes.upgrades(level, grade)) {
            int limit = roundLimit(level, recipe, stored);
            if (limit < 0) {
                continue;
            }
            int allowed = Math.clamp(limit - stored, 0, space);
            // With the other tank occupied, a pipe cannot stage more than one tank.
            int excess = limit - fluids.input.getCapacity();
            if (excess > 0 && excess > availableBottles(grade) * BOTTLE) {
                allowed = 0;
            }
            if (fallback < 0) {
                fallback = allowed;
            }
            if (countIngredients(recipe) > 0) {
                if (active == null || recipe.id().equals(active)) {
                    return allowed;
                }
                if (stocked < 0) {
                    stocked = allowed;
                }
            }
        }
        if (stocked >= 0) {
            return stocked;
        }
        return fallback >= 0 ? fallback : space;
    }

    private int intermediateAmount(int grade) {
        return fluids.intermediate && tier(fluids.output) == grade ? fluids.output.getFluidAmount() : 0;
    }

    // Reserve the grade boundary for recirculation, even with a continuous supply.
    // A negative limit means there is no usable route from this recipe to the target.
    private int roundLimit(Level world, InkRecipes.Upgrade recipe, int stored) {
        int capacity = fluids.input.getCapacity();
        int next = recipe.outputTier();
        if (next > target || recipe.inputAmount() > capacity || recipe.outputAmount() > capacity) {
            return -1;
        }
        if (next == target) {
            return capacity;
        }
        int held = tier(fluids.output);
        int goal = fluids.intermediate && next < held && held < target ? held : target;
        int needed = requiredForNextStage(world, next, goal, capacity);
        if (needed == Integer.MAX_VALUE) {
            return -1;
        }
        int missing = Math.max(0, needed - intermediateAmount(next));
        long rounds = Math.max(Math.ceilDiv(missing, recipe.outputAmount()), Math.ceilDiv(stored, recipe.inputAmount()));
        // An in-place conversion can also reserve unopened bottles until the group finishes.
        return (int) Math.min(goal < target ? Integer.MAX_VALUE : capacity, rounds * recipe.inputAmount());
    }

    private boolean takeWater(ServerLevel server) {
        for (int slot = 0; slot < INPUT_SLOTS; slot++) {
            ItemStack source = getItem(slot);
            if (source.is(Items.WATER_BUCKET) && fluids.waterSpace() >= 1000) {
                fluids.water += 1000;
                UUID owner = bucketOwners[slot];
                bucketOwners[slot] = null;
                removeItem(slot, 1);
                Player player = owner == null ? null : server.getPlayerByUUID(owner);
                ItemStack bucket = new ItemStack(Items.BUCKET);
                if (player == null || !player.addItem(bucket)) {
                    Containers.dropItemStack(server, worldPosition.getX() + 0.5, worldPosition.getY() + 1,
                            worldPosition.getZ() + 0.5, bucket);
                }
                return true;
            }
            if (isWaterBottle(source) && fluids.waterSpace() >= BOTTLE && glassSpace() > 0) {
                fluids.water += BOTTLE;
                removeItem(slot, 1);
                addGlass(1);
                return true;
            }
        }
        return false;
    }

    private int glassSpace() {
        ItemStack glass = getItem(GLASS);
        if (glass.isEmpty()) {
            return 64;
        }
        return ItemStack.isSameItemSameComponents(glass, new ItemStack(Items.GLASS_BOTTLE))
                ? Math.max(0, Math.min(64, glass.getMaxStackSize()) - glass.getCount()) : 0;
    }

    private void addGlass(int count) {
        if (getItem(GLASS).isEmpty()) {
            items.set(GLASS, new ItemStack(Items.GLASS_BOTTLE, count));
        } else {
            getItem(GLASS).grow(count);
        }
    }

    boolean wash(ServerLevel server, RandomSource random) {
        if (fluids.water < BOTTLE || fluids.intermediate) {
            return stopBatches();
        }
        int limit = Math.min(CauldronConfig.PARALLEL_BATCHES.get(), fluids.water / BOTTLE);
        WashPlan plan = new WashPlan();
        boolean changed = batches.advanceWashes(limit, plan::reserve, slot -> {
            int grade = plan.grades[slot];
            removeItem(slot, 1);
            if (random.nextFloat() < InkRecipes.recycleChance()) {
                // Free the tank between different grades that finish on the same tick.
                if (room(fluids.output, grade) < BOTTLE) {
                    bottle(server, fluids.output, false);
                }
                fluids.output.fill(new FluidStack(InkRecipes.fluid(grade), BOTTLE), EXECUTE);
                fluids.water -= BOTTLE;
                plan.succeeded = true;
            } else {
                plan.failed = true;
            }
        });
        if (plan.succeeded) {
            effect(server, SoundEvents.BREWING_STAND_BREW, ParticleTypes.SPLASH);
        }
        if (plan.failed) {
            effect(server, SoundEvents.FIRE_EXTINGUISH, ParticleTypes.SMOKE);
        }
        return changed;
    }

    // Reserve for the all-success case. Bottled results can be different grades;
    // all unbottled results must share the single output tank.
    private final class WashPlan {
        private final int[] reserved = new int[INPUT_SLOTS];
        private final int[] grades = new int[INPUT_SLOTS];
        private final int[] bottled = new int[MACHINE_SLOTS - FIRST_PRODUCT];
        private int glass = getItem(GLASS).getCount();
        private int tankGrade = tier(fluids.output);
        private int space = fluids.output.getSpace();
        private boolean succeeded;
        private boolean failed;

        private boolean reserve(int slot) {
            ItemStack stack = getItem(slot);
            if (reserved[slot] >= stack.getCount() || space < BOTTLE) {
                return false;
            }
            int grade = reserved[slot] == 0 ? InkRecipes.scrollTier(stack) : grades[slot];
            if (grade < 0 || (tankGrade >= 0 && tankGrade != grade)) {
                return false;
            }
            if (tankGrade < 0 && glass > 0 && bottled[grade] < bottleSpace(grade)) {
                glass--;
                bottled[grade]++;
            } else {
                tankGrade = grade;
                space -= BOTTLE;
            }
            grades[slot] = grade;
            reserved[slot]++;
            return true;
        }
    }

    private void brew(ServerLevel server, UpgradePlan plan) {
        var recipe = plan.recipe();
        int done = batches.advance(recipe.id(), plan.count(), recipe.ticks(), plan.direct());
        if (done > 0) {
            if (plan.reservedBottles() > 0) {
                openBottles(plan.grade(), plan.reservedBottles());
            }
            fluids.input.drain(done * recipe.inputAmount() - plan.reservedBottles() * BOTTLE, EXECUTE);
            consumeIngredients(recipe, done);
            FluidTank destination = plan.direct() ? fluids.input : fluids.output;
            destination.fill(new FluidStack(InkRecipes.fluid(recipe.outputTier()), done * recipe.outputAmount()), EXECUTE);
            fluids.intermediate = recipe.outputTier() < target;
            effect(server, SoundEvents.BREWING_STAND_BREW, ParticleTypes.WITCH);
            recirculateFullStage(server);
        }
    }

    private UpgradePlan selectUpgradePlan(Level world) {
        int input = tier(fluids.input);
        if (input >= 0) {
            return planForGrade(world, input);
        }
        // Prefer a full stage. While lower grades can still feed it, keep accumulating
        // in the output tank; otherwise run as many batches as are ready now.
        int tried = 0;
        UpgradePlan partial = null;
        if (fluids.intermediate) {
            int grade = tier(fluids.output);
            partial = planForGrade(world, grade);
            if (partial != null && intermediateAmount(grade) + partial.pourNow() * BOTTLE
                    >= requiredForNextStage(world, grade, target, fluids.input.getCapacity())) {
                return partial;
            }
            tried = 1 << grade;
        }
        for (int slot = 0; slot < INPUT_SLOTS; slot++) {
            int grade = InkRecipes.tier(getItem(slot));
            if (grade < 0 || grade >= target || (tried & (1 << grade)) != 0) {
                continue;
            }
            tried |= 1 << grade;
            UpgradePlan plan = planForGrade(world, grade);
            if (plan != null) {
                return plan;
            }
        }
        // A gap between pipe deliveries is not the end of the supply. Do not
        // occupy the output with a grade we cannot replenish in one input tank.
        int source = fluids.pipeTier;
        int capacity = fluids.input.getCapacity();
        if (partial != null && partial.pourNow() == 0 && source >= 0 && source < partial.grade()
                && requiredInput(world, source, partial.recipe().outputTier(), capacity) > capacity) {
            return null;
        }
        return partial;
    }

    private UpgradePlan planForGrade(Level world, int grade) {
        if (grade >= target) {
            return null;
        }
        int capacity = fluids.input.getCapacity();
        int pending = intermediateAmount(grade);
        int stored = fluids.input.getFluidAmount() + pending;
        int bottleSpace = Math.max(0, capacity - stored) / BOTTLE;
        int stock = availableBottles(grade);
        if ((stored == 0 && stock == 0) || (pending > 0 && stored > capacity)) {
            return null;
        }
        int held = pending > 0 ? -1 : tier(fluids.output);
        UpgradePlan fallback = null;
        ResourceLocation active = batches.recipeId();
        for (var recipe : InkRecipes.upgrades(world, grade)) {
            if (fallback != null && !recipe.id().equals(active)) {
                continue;
            }
            int limit = roundLimit(world, recipe, stored);
            int next = recipe.outputTier();
            if (limit < 0 || (held >= 0 && !fluids.intermediate && next < target)) {
                continue;
            }
            boolean direct = fluids.intermediate && next < held && held < target;
            int available = stored + (direct ? stock : Math.min(stock, bottleSpace)) * BOTTLE;
            int amount = Math.min(available, Math.max(stored, limit));
            if (amount < recipe.inputAmount()) {
                continue;
            }
            int count = Math.min(amount / recipe.inputAmount(), countIngredients(recipe));
            if (direct) {
                // A higher intermediate occupies the output. Only switch the input
                // in place if it can be converted in full, without mixing grades.
                long made = (long) count * recipe.outputAmount();
                if (made > capacity || made < requiredForNextStage(world, next, held, capacity)) {
                    continue;
                }
            } else {
                int space = pending > 0 ? capacity : room(fluids.output, next);
                count = Math.min(count, space / recipe.outputAmount());
            }
            if (count < 1) {
                continue;
            }
            int cost = count * recipe.inputAmount();
            int bottles = Math.ceilDiv(Math.max(0, cost - stored), BOTTLE);
            if (direct && stored + bottles * BOTTLE != cost) {
                continue;
            }
            // Only a whole-tank group can draw the excess directly from bottles.
            // Recheck those stacks and glass space every tick, just like reagents.
            int pour = Math.min(bottles, bottleSpace);
            UpgradePlan candidate = new UpgradePlan(recipe, grade, pour, bottles - pour, count, direct);
            if (active == null || recipe.id().equals(active)) {
                return candidate;
            }
            fallback = candidate;
        }
        return fallback;
    }

    private int countIngredients(InkRecipes.Upgrade recipe) {
        int count = 0;
        for (int slot = 0; slot < INPUT_SLOTS; slot++) {
            ItemStack stack = getItem(slot);
            if (recipe.matches(stack)) {
                count += stack.getCount();
            }
        }
        return count;
    }

    private void consumeIngredients(InkRecipes.Upgrade recipe, int count) {
        for (int slot = 0; slot < INPUT_SLOTS && count > 0; slot++) {
            ItemStack stack = getItem(slot);
            if (!recipe.matches(stack)) {
                continue;
            }
            count -= removeItem(slot, count).getCount();
        }
    }

    private record UpgradePlan(InkRecipes.Upgrade recipe, int grade, int pourNow, int reservedBottles,
                               int count, boolean direct) {
    }

    private boolean stopBatches() {
        if (!batches.active()) {
            return false;
        }
        batches.reset();
        return true;
    }

    private boolean recirculateFullStage(ServerLevel server) {
        if (!fluids.intermediate || target < 0) {
            return false;
        }
        int grade = tier(fluids.output);
        int amount = fluids.output.getFluidAmount();
        int combined = amount + fluids.input.getFluidAmount();
        if (grade < 0 || grade >= target || room(fluids.input, grade) < amount
                || combined < requiredForNextStage(server, grade, target, fluids.output.getCapacity())) {
            return false;
        }
        transferIntermediate();
        return true;
    }

    private void transferIntermediate() {
        fluids.input.fill(fluids.output.drain(fluids.output.getFluidAmount(), EXECUTE), EXECUTE);
        fluids.intermediate = false;
    }

    // Gather enough of the same grade before changing tanks. Moving just one recipe's
    // worth too soon can strand the next intermediate grade in the only output tank.
    private static int requiredForNextStage(Level level, int from, int goal, int capacity) {
        int required = requiredInput(level, from, goal, capacity);
        return required == Integer.MAX_VALUE ? required : Math.min(capacity, required);
    }

    // Keep the first step's full cost so callers can tell whether it fits in one tank.
    private static int requiredInput(Level level, int from, int goal, int capacity) {
        int best = Integer.MAX_VALUE;
        for (InkRecipes.Upgrade step : InkRecipes.upgrades(level, from)) {
            if (step.outputTier() > goal || step.inputAmount() > capacity || step.outputAmount() > capacity) {
                continue;
            }
            int next = step.outputTier() == goal ? 1
                    : requiredForNextStage(level, step.outputTier(), goal, capacity);
            if (next == Integer.MAX_VALUE) {
                continue;
            }
            int batches = Math.ceilDiv(next, step.outputAmount());
            best = Math.min(best, batches * step.inputAmount());
        }
        return best;
    }

    private int bottleSpace(int grade) {
        ItemStack glass = getItem(GLASS);
        if (grade < 0 || !glass.is(Items.GLASS_BOTTLE)) {
            return 0;
        }
        ItemStack result = getItem(FIRST_PRODUCT + grade);
        if (!result.isEmpty() && !ItemStack.isSameItemSameComponents(result, new ItemStack(InkRecipes.bottle(grade)))) {
            return 0;
        }
        return Math.max(0, Math.min(glass.getCount(), 64 - result.getCount()));
    }

    private boolean canClear(FluidTank tank) {
        return !tank.isEmpty() && tank.getFluidAmount() / BOTTLE <= bottleSpace(tier(tank));
    }

    private boolean bottle(ServerLevel server, FluidTank tank, boolean clear) {
        if (tank.isEmpty() || (clear && !canClear(tank))) {
            return false;
        }
        int grade = tier(tank);
        int count = Math.min(tank.getFluidAmount() / BOTTLE, bottleSpace(grade));
        if (count > 0) {
            getItem(GLASS).shrink(count);
            int slot = FIRST_PRODUCT + grade;
            if (getItem(slot).isEmpty()) {
                items.set(slot, new ItemStack(InkRecipes.bottle(grade), count));
            } else {
                getItem(slot).grow(count);
            }
            effect(server, SoundEvents.BOTTLE_FILL, ParticleTypes.SPLASH);
        }
        if (clear || count > 0) {
            tank.drain(clear ? tank.getFluidAmount() : count * BOTTLE, EXECUTE);
            if (tank == fluids.output && tank.isEmpty()) {
                fluids.intermediate = false;
            }
            return true;
        }
        return false;
    }

    public boolean press(int button, Player player) {
        if (!(level instanceof ServerLevel server) || !stillValid(player)) {
            return false;
        }
        switch (button) {
            case 0 -> {
                washing = !washing;
                target = -1;
                batches.reset();
            }
            case 1, 2, 3, 4, 5, 6 -> {
                int requested = button == 6 ? -1 : button - 1;
                if (washing || requested == target || (requested >= 0 && requested <= tier(fluids.input))) {
                    return false;
                }
                batches.reset();
                target = requested;
                if (target >= 0 && target == tier(fluids.output)) {
                    fluids.intermediate = false;
                }
            }
            case 7 -> {
                if (!bottle(server, fluids.input, true)) {
                    return false;
                }
                if (!washing) {
                    batches.reset();
                }
            }
            case 8 -> {
                if (!bottle(server, fluids.output, true)) {
                    return false;
                }
            }
            case 9 -> {
                if (!washing || fluids.water == 0) {
                    return false;
                }
                fluids.water = 0;
                batches.reset();
            }
            default -> {
                return false;
            }
        }
        setChanged();
        return true;
    }

    private void effect(ServerLevel server, SoundEvent sound, ParticleOptions particles) {
        server.playSound(null, worldPosition, sound, SoundSource.BLOCKS, 0.55F, 1.0F);
        server.sendParticles(particles, worldPosition.getX() + 0.5, worldPosition.getY() + 1.05,
                worldPosition.getZ() + 0.5, 5, 0.2, 0.08, 0.2, 0.02);
    }

    public ContainerData data() {
        return new ContainerData() {
            @Override
            public int get(int index) {
                return switch (index) {
                    case 0 -> washing ? 1 : 0;
                    case 1 -> target;
                    case 2 -> tier(fluids.input);
                    case 3 -> fluids.input.getFluidAmount();
                    case 4 -> tier(fluids.output);
                    case 5 -> fluids.output.getFluidAmount();
                    case 6 -> fluids.water;
                    case 7 -> CauldronConfig.TANK_CAPACITY.get();
                    case 8 -> CauldronConfig.WATER_CAPACITY.get();
                    case 9 -> paused ? 1 : 0;
                    case 10 -> CauldronConfig.PARALLEL_BATCHES.get();
                    case 11, 12, 13, 14 -> batches.progress(index - 11);
                    case 15 -> canClear(fluids.input) ? 1 : 0;
                    case 16 -> canClear(fluids.output) ? 1 : 0;
                    case 17 -> fluids.intermediate ? 1 : 0;
                    default -> 0;
                };
            }

            @Override
            public void set(int index, int value) {
                // Only the client-side SimpleContainerData receives menu synchronization.
            }

            @Override
            public int getCount() {
                return 18;
            }
        };
    }

    private static boolean isWaterBottle(ItemStack stack) {
        return stack.is(Items.POTION) && stack.getOrDefault(DataComponents.POTION_CONTENTS,
                PotionContents.EMPTY).is(Potions.WATER);
    }

    static boolean accepts(Level level, boolean washing, int slot, ItemStack stack) {
        if (slot >= 0 && slot < INPUT_SLOTS) {
            return washing ? InkRecipes.isScroll(stack) || stack.is(Items.WATER_BUCKET) || isWaterBottle(stack)
                    : InkRecipes.tier(stack) >= 0 || level != null && InkRecipes.isMaterial(level, stack);
        }
        return slot == GLASS && stack.is(Items.GLASS_BOTTLE);
    }

    @Override
    public void setItem(int slot, ItemStack stack) {
        if (slot >= 0 && slot < INPUT_SLOTS) {
            if (washing && !ItemStack.isSameItemSameComponents(getItem(slot), stack)) {
                batches.forgetScrolls(slot);
            }
            bucketOwners[slot] = null;
        }
        super.setItem(slot, stack);
    }

    void insertedBy(int slot, Player player) {
        if (slot >= 0 && slot < INPUT_SLOTS && getItem(slot).is(Items.WATER_BUCKET)) {
            bucketOwners[slot] = player.getUUID();
            setChanged();
        }
    }

    @Override
    public boolean canPlaceItem(int slot, ItemStack stack) {
        return accepts(level, washing, slot, stack);
    }

    @Override
    public boolean canTakeItem(Container destination, int slot, ItemStack stack) {
        return slot >= FIRST_PRODUCT && slot < MACHINE_SLOTS && InkRecipes.tier(stack) == slot - FIRST_PRODUCT;
    }

    @Override
    public int[] getSlotsForFace(Direction side) {
        return SLOTS;
    }

    @Override
    public boolean canPlaceItemThroughFace(int slot, ItemStack stack, Direction side) {
        return canPlaceItem(slot, stack);
    }

    @Override
    public boolean canTakeItemThroughFace(int slot, ItemStack stack, Direction side) {
        return canTakeItem(this, slot, stack);
    }

    public IItemHandler itemHandler() {
        return itemPort;
    }

    public IFluidHandler fluidHandler() {
        return fluids;
    }

    @Override
    public int getContainerSize() {
        return MACHINE_SLOTS;
    }

    @Override
    protected NonNullList<ItemStack> getItems() {
        return items;
    }

    @Override
    protected void setItems(NonNullList<ItemStack> stacks) {
        items = stacks;
    }

    @Override
    protected Component getDefaultName() {
        return getBlockState().getBlock().getName();
    }

    @Override
    protected AbstractContainerMenu createMenu(int id, Inventory inventory) {
        return new InkCauldronMenu(id, inventory, this);
    }

    public void dropContents(ServerLevel server) {
        Containers.dropContents(server, worldPosition, items);
    }

    @Override
    protected void collectImplicitComponents(DataComponentMap.Builder components) {
        super.collectImplicitComponents(components);
        // The loot table copies only fluids and the custom name. Slots drop separately.
        if (!fluids.isEmpty() && level != null) {
            CompoundTag tag = new CompoundTag();
            fluids.save(tag, level.registryAccess());
            BlockEntity.addEntityType(tag, getType());
            components.set(DataComponents.BLOCK_ENTITY_DATA, CustomData.of(tag));
        }
    }

    @Override
    protected void saveAdditional(CompoundTag tag, HolderLookup.Provider registries) {
        super.saveAdditional(tag, registries);
        ContainerHelper.saveAllItems(tag, items, registries);
        tag.putInt("InputSlotCount", INPUT_SLOTS);
        fluids.save(tag, registries);
        batches.save(tag);
        tag.putBoolean("Washing", washing);
        tag.putInt("Target", target);
        CompoundTag owners = new CompoundTag();
        for (int slot = 0; slot < INPUT_SLOTS; slot++) {
            if (bucketOwners[slot] != null && getItem(slot).is(Items.WATER_BUCKET)) {
                owners.putUUID(Integer.toString(slot), bucketOwners[slot]);
            }
        }
        if (!owners.isEmpty()) {
            tag.put("BucketOwners", owners);
        }
    }

    @Override
    protected void loadAdditional(CompoundTag tag, HolderLookup.Provider registries) {
        super.loadAdditional(tag, registries);
        items = NonNullList.withSize(MACHINE_SLOTS, ItemStack.EMPTY);
        ContainerHelper.loadAllItems(tag, items, registries);
        if (!tag.contains("InputSlotCount")) {
            // Legacy saves stored the glass and five products right after two inputs.
            for (int slot = 7; slot >= 2; slot--) {
                items.set(GLASS + slot - 2, items.get(slot));
                items.set(slot, ItemStack.EMPTY);
            }
        }
        fluids.load(tag, registries);
        batches.load(tag, items);
        washing = tag.getBoolean("Washing");
        target = !washing && tag.contains("Target") ? Math.clamp(tag.getInt("Target"), -1, 4) : -1;
        CompoundTag owners = tag.getCompound("BucketOwners");
        for (int slot = 0; slot < INPUT_SLOTS; slot++) {
            String key = Integer.toString(slot);
            bucketOwners[slot] = null;
            if (getItem(slot).is(Items.WATER_BUCKET)) {
                if (owners.hasUUID(key)) {
                    bucketOwners[slot] = owners.getUUID(key);
                } else if (slot == 1 && tag.hasUUID("BucketOwner")) {
                    bucketOwners[slot] = tag.getUUID("BucketOwner");
                }
            }
        }
    }
}
