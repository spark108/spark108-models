package team.spark108.models.client;

import org.junit.jupiter.api.Test;
import team.spark108.models.StatueType;

import javax.imageio.ImageIO;
import java.awt.image.BufferedImage;
import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.HashSet;
import java.util.Set;

import static org.junit.jupiter.api.Assertions.*;
import static team.spark108.models.client.StatueLod.*;

public class StatueLodTest {
    @Test
    public void fancyGraphics() {
        assertSame(ORIGINAL, select(true, 0));
        assertSame(ORIGINAL, select(true, Math.nextDown(16.0 * 16)));
        assertSame(LOD1, select(true, 16 * 16));
        assertSame(LOD1, select(true, Math.nextDown(32.0 * 32)));
        assertSame(LOD2, select(true, 32 * 32));
        assertSame(LOD2, select(true, Math.nextDown(64.0 * 64)));
        assertNull(select(true, 64 * 64));
    }

    @Test
    public void fastGraphics() {
        assertSame(LOD1, select(false, 0));
        assertSame(LOD1, select(false, Math.nextDown(8.0 * 8)));
        assertSame(LOD2, select(false, 8 * 8));
        assertSame(LOD2, select(false, Math.nextDown(32.0 * 32)));
        assertNull(select(false, 32 * 32));
    }

    @Test
    public void allLevelsPreserveScalePaletteAndLighting() throws IOException {
        for (StatueType type : StatueType.values()) {
            double[] original = null;
            for (StatueLod level : values()) {
                String path = "/assets/spark108models/models/" + type.id + level.suffix + ".obj";
                try (InputStream stream = getClass().getResourceAsStream(path)) {
                    assertNotNull(stream, path);
                    StatueMesh mesh = StatueMesh.read(new BufferedReader(new InputStreamReader(stream, StandardCharsets.US_ASCII)));
                    double[] bounds = {Double.MAX_VALUE, -Double.MAX_VALUE, Double.MAX_VALUE,
                            -Double.MAX_VALUE, Double.MAX_VALUE, -Double.MAX_VALUE};
                    Set<Integer> light = new HashSet<>();
                    float[] data = mesh.vertices;
                    assertEquals(0, data.length % (StatueMesh.STRIDE * 3), path);
                    for (int i = 0; i < data.length; i += StatueMesh.STRIDE) {
                        for (int axis = 0; axis < 3; axis++) {
                            int min = 2 * axis;
                            bounds[min] = Math.min(bounds[min], data[i + axis]);
                            bounds[min + 1] = Math.max(bounds[min + 1], data[i + axis]);
                        }
                        assertTrue(data[i + 3] >= 0 && data[i + 3] <= 1, path);
                        assertTrue(data[i + 4] >= 0 && data[i + 4] <= 1, path);
                        light.add((int) data[i + 5]);
                    }
                    // The smiling pose has closed eyes, so none of its meshes have an ice_ group.
                    Set<Integer> expectedLight = type == StatueType.TOHRU_SMILE ? Set.of(0, 8) : Set.of(0, 8, 15);
                    assertEquals(expectedLight, light, path);
                    assertEquals(0, bounds[2], 1e-6, path);
                    assertEquals(type.height, bounds[3], 1e-6, path);
                    if (level == ORIGINAL) original = bounds;
                    else assertArrayEquals(original, bounds, 1e-6, path);
                }
            }
        }
    }

    @Test
    public void statuesHaveInventorySpritesAndPalettes() throws IOException {
        String root = "/assets/spark108models/";
        for (StatueType type : StatueType.values()) {
            assertNotNull(getClass().getResource(root + "models/" + type.id + ".png"));
            BufferedImage icon = ImageIO.read(getClass().getResource(root + "textures/blocks/" + type.id + ".png"));
            assertEquals(64, icon.getWidth());
            assertEquals(64, icon.getHeight());
            assertEquals(0, icon.getRGB(0, 0) >>> 24);
            assertEquals(255, icon.getRGB(32, 32) >>> 24);
        }
    }

    @Test
    public void eachLevelReducesGeometryAndKeepsTheOriginalGroupsAndPalette() throws IOException {
        for (StatueType type : StatueType.values()) {
            Set<String> groups = new HashSet<>();
            Set<String> palette = new HashSet<>();
            int previous = Integer.MAX_VALUE;
            for (StatueLod level : values()) {
                String path = "/assets/spark108models/models/" + type.id + level.suffix + ".obj";
                InputStream stream = getClass().getResourceAsStream(path);
                assertNotNull(stream, path);
                Set<String> current = new HashSet<>();
                int faces = 0;
                try (BufferedReader in = new BufferedReader(new InputStreamReader(stream, StandardCharsets.US_ASCII))) {
                    for (String line; (line = in.readLine()) != null; ) {
                        if (line.startsWith("f ")) faces++;
                        if (line.startsWith("g ")) current.add(line);
                        if (line.startsWith("vt ")) {
                            if (level == ORIGINAL) palette.add(line);
                            else assertTrue(palette.contains(line), path);
                        }
                    }
                }
                if (level == ORIGINAL) groups.addAll(current);
                assertEquals(groups, current, path);
                assertTrue(faces > 0 && faces < previous, path);
                if (level == LOD1) assertTrue(faces <= 10000, path);
                if (level == LOD2) assertTrue(faces <= 4000, path);
                previous = faces;
            }
        }
    }
}
