package checks;

import java.io.Reader;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.List;
import java.util.Map;
import java.util.function.Function;
import java.util.zip.ZipFile;

// Obfuscated client 1.21.1 names come from the bundled official mappings.
public class SakuraModelCheck {
    public static void main(String[] args) throws Exception {
        Class<?> block = Class.forName("ggb");
        try (ZipFile zip = new ZipFile(args[0])) {
            String path = "assets/irons_spells_addenda/models/item/";
            Object parent = load(zip, path + "wreath_staff_body.json", block);
            Object skin = load(zip, path + "sakura_wreath_staff_body.json", block);
            Function<Object, Object> parents = name -> {
                if (name.toString().equals("irons_spells_addenda:item/wreath_staff_body")) return parent;
                throw new AssertionError(name);
            };
            block.getMethod("a", Function.class).invoke(skin, parents);
            List<?> elements = (List<?>) block.getMethod("a").invoke(skin);
            int faces = 0;
            for (Object e : elements) faces += ((Map<?,?>)e.getClass().getField("c").get(e)).size();
            if (elements != block.getMethod("a").invoke(parent) || faces == 0) throw new AssertionError();
            for (String ref : List.of("#0", "particle")) {
                Object material = block.getMethod("c", String.class).invoke(skin, ref);
                Object texture = material.getClass().getMethod("b").invoke(material);
                if (!texture.toString().equals("irons_spells_addenda:item/sakura_wreath_staff_body")) throw new AssertionError(texture);
                System.out.println(ref + " resolves to " + texture);
            }
            System.out.println("Minecraft 1.21.1 resolved body: " + elements.size() + " original elements, " + faces + " faces.");
        }
    }
    private static Object load(ZipFile z, String file, Class<?> block) throws Exception {
        try (Reader reader = new InputStreamReader(z.getInputStream(z.getEntry(file)), StandardCharsets.UTF_8)) {
            return block.getMethod("a", Reader.class).invoke(null, reader);
        }
    }
}
