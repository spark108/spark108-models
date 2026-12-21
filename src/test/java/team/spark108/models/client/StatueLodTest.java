package team.spark108.models.client;

import net.minecraftforge.client.model.obj.WavefrontObject;
import org.junit.Test;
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

import static org.junit.Assert.*;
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
    public void forgeLoadsAllLevelsAtTheSameScale() throws IOException {
        for (StatueType type : StatueType.values()) {
            double[] original = null;
            for (StatueLod level : values()) {
                String path = "/assets/spark108models/models/" + type.id + level.suffix + ".obj";
                try (InputStream stream = getClass().getResourceAsStream(path)) {
                    assertNotNull(path, stream);
                    WavefrontObject model = new WavefrontObject(path, stream);
                    double[] bounds = {
                            model.vertices.stream().mapToDouble(v -> v.x).min().getAsDouble(),
                            model.vertices.stream().mapToDouble(v -> v.x).max().getAsDouble(),
                            model.vertices.stream().mapToDouble(v -> v.y).min().getAsDouble(),
                            model.vertices.stream().mapToDouble(v -> v.y).max().getAsDouble(),
                            model.vertices.stream().mapToDouble(v -> v.z).min().getAsDouble(),
                            model.vertices.stream().mapToDouble(v -> v.z).max().getAsDouble()
                    };
                    assertEquals(path, 0, bounds[2], 1e-6);
                    assertEquals(path, type.height, bounds[3], 1e-6);
                    if (level == ORIGINAL) original = bounds;
                    else assertArrayEquals(path, original, bounds, 1e-6);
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
                assertNotNull(path, stream);
                Set<String> current = new HashSet<>();
                int faces = 0;
                try (BufferedReader in = new BufferedReader(new InputStreamReader(stream, StandardCharsets.US_ASCII))) {
                    for (String line; (line = in.readLine()) != null; ) {
                        if (line.startsWith("f ")) faces++;
                        if (line.startsWith("g ")) current.add(line);
                        if (line.startsWith("vt ")) {
                            if (level == ORIGINAL) palette.add(line);
                            else assertTrue(path, palette.contains(line));
                        }
                    }
                }
                if (level == ORIGINAL) groups.addAll(current);
                assertEquals(path, groups, current);
                assertTrue(path, faces > 0 && faces < previous);
                if (level == LOD1) assertTrue(path, faces <= 10000);
                if (level == LOD2) assertTrue(path, faces <= 4000);
                previous = faces;
            }
        }
    }
}
