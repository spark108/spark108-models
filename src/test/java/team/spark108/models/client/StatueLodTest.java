package team.spark108.models.client;

import org.junit.Test;
import team.spark108.models.StatueType;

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
                previous = faces;
            }
        }
    }
}
