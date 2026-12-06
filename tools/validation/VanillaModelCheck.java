package checks;

import java.io.Reader;
import java.io.StringReader;
import java.lang.reflect.InvocationTargetException;
import java.lang.reflect.Method;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import java.util.Map;

// Names are resolved from Mojang's official 1.21.1 client mappings.
public class VanillaModelCheck {
    public static void main(String[] args) throws Exception {
        Class<?> blockModel = Class.forName("ggb");
        Method fromStream = blockModel.getMethod("a", Reader.class);
        Object body;
        try (Reader reader = Files.newBufferedReader(Path.of(args[0]))) {
            body = fromStream.invoke(null, reader);
        }
        List<?> elements = (List<?>) blockModel.getMethod("a").invoke(body);
        int faces = 0;
        for (Object element : elements) {
            faces += ((Map<?, ?>) element.getClass().getField("c").get(element)).size();
        }
        if (elements.isEmpty() || faces == 0) throw new AssertionError("No geometry was parsed");
        System.out.printf("Minecraft 1.21.1 BlockModel.fromStream: %d elements, %d faces%n", elements.size(), faces);
        System.out.println("Parser jar: " + blockModel.getProtectionDomain().getCodeSource().getLocation());
        String invalid = "{\"elements\":[{\"from\":[-17,0,0],\"to\":[1,1,1],\"faces\":{\"south\":{\"texture\":\"#0\"}}}]}";
        try {
            fromStream.invoke(null, new StringReader(invalid));
            throw new AssertionError("Parser accepted an invalid element");
        } catch (InvocationTargetException ex) {
            if (!ex.getCause().getClass().getName().equals("com.google.gson.JsonParseException")) throw ex;
            System.out.println("Negative control rejected: " + ex.getCause().getMessage());
        }
    }
}
