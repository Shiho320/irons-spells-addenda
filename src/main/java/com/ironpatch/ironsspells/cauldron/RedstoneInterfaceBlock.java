package com.ironpatch.ironsspells.cauldron;

import com.ironpatch.ironsspells.registry.ModMachines;
import com.mojang.serialization.MapCodec;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.component.DataComponents;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelAccessor;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

import javax.annotation.Nullable;
import java.util.Map;

/** FACING points into the attached machine, never at the player. */
public final class RedstoneInterfaceBlock extends HorizontalDirectionalBlock {
    public static final MapCodec<RedstoneInterfaceBlock> CODEC = simpleCodec(RedstoneInterfaceBlock::new);
    private static final Map<Direction, VoxelShape> SHAPES = Map.of(
            Direction.NORTH, box(3, 3, 0, 13, 13, 4),
            Direction.SOUTH, box(3, 3, 12, 13, 13, 16),
            Direction.WEST, box(0, 3, 3, 4, 13, 13),
            Direction.EAST, box(12, 3, 3, 16, 13, 13));

    public RedstoneInterfaceBlock(Properties properties) {
        super(properties);
        registerDefaultState(stateDefinition.any().setValue(FACING, Direction.NORTH));
    }

    @Override
    protected MapCodec<RedstoneInterfaceBlock> codec() {
        return CODEC;
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(FACING);
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return SHAPES.get(state.getValue(FACING));
    }

    @Nullable
    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        Direction face = context.getClickedFace();
        if (context.replacingClickedOnBlock() || !face.getAxis().isHorizontal()) {
            return null;
        }
        BlockState state = defaultBlockState().setValue(FACING, face.getOpposite());
        var overrides = context.getItemInHand().get(DataComponents.BLOCK_STATE);
        if (overrides != null && overrides.apply(state) != state) {
            return null;
        }
        return state.canSurvive(context.getLevel(), context.getClickedPos()) ? state : null;
    }

    @Override
    protected boolean canSurvive(BlockState state, LevelReader level, BlockPos pos) {
        return level.getBlockState(pos.relative(state.getValue(FACING))).is(ModMachines.THUNDER_CAULDRON.get());
    }

    @Override
    protected BlockState updateShape(BlockState state, Direction side, BlockState neighbor, LevelAccessor level,
                                     BlockPos pos, BlockPos neighborPos) {
        if (side == state.getValue(FACING) && !neighbor.is(ModMachines.THUNDER_CAULDRON.get())) {
            return Blocks.AIR.defaultBlockState();
        }
        return super.updateShape(state, side, neighbor, level, pos, neighborPos);
    }

    @Override
    public boolean canConnectRedstone(BlockState state, BlockGetter level, BlockPos pos, @Nullable Direction direction) {
        return direction != null;
    }

    static boolean isPaused(Level level, BlockPos machine) {
        for (Direction side : Direction.Plane.HORIZONTAL) {
            BlockPos pos = machine.relative(side);
            BlockState state = level.getBlockState(pos);
            if (state.is(ModMachines.REDSTONE_INTERFACE.get()) && state.getValue(FACING) == side.getOpposite()
                    && level.hasNeighborSignal(pos)) {
                return true;
            }
        }
        return false;
    }
}
