package team.spark108.models.client;

import it.unimi.dsi.fastutil.floats.FloatArrayList;

import java.io.BufferedReader;
import java.io.IOException;
import java.util.StringTokenizer;

/** Triangulated OBJ meshes use per-corner palette coordinates and named lighting groups. */
final class StatueMesh {
    static final int STRIDE = 6; // x, y, z, u, v, minimum light
    final float[] vertices;

    private StatueMesh(float[] vertices) {
        this.vertices = vertices;
    }

    static StatueMesh read(BufferedReader reader) throws IOException {
        FloatArrayList positions = new FloatArrayList();
        FloatArrayList texture = new FloatArrayList();
        FloatArrayList vertices = new FloatArrayList();
        int light = 0;
        int lineNumber = 0;
        try {
            for (String line; (line = reader.readLine()) != null; ) {
                lineNumber++;
                StringTokenizer parts = new StringTokenizer(line);
                if (!parts.hasMoreTokens()) continue;
                switch (parts.nextToken()) {
                    case "v" -> {
                        positions.add(Float.parseFloat(parts.nextToken()));
                        positions.add(Float.parseFloat(parts.nextToken()));
                        positions.add(Float.parseFloat(parts.nextToken()));
                    }
                    case "vt" -> {
                        texture.add(Float.parseFloat(parts.nextToken()));
                        texture.add(1.0F - Float.parseFloat(parts.nextToken()));
                    }
                    case "g" -> {
                        String group = parts.hasMoreTokens() ? parts.nextToken() : "";
                        light = group.startsWith("ice_") ? 15 : group.startsWith("frost_") ? 8 : 0;
                    }
                    case "f" -> {
                        for (int corner = 0; corner < 3; corner++) {
                            String pair = parts.nextToken();
                            int slash = pair.indexOf('/');
                            int normal = pair.indexOf('/', slash + 1);
                            int vertex = Integer.parseInt(pair, 0, slash, 10);
                            int uv = Integer.parseInt(pair, slash + 1, normal < 0 ? pair.length() : normal, 10);
                            append(vertices, positions, vertex, 3);
                            append(vertices, texture, uv, 2);
                            vertices.add(light);
                        }
                        if (parts.hasMoreTokens() && !parts.nextToken().startsWith("#")) {
                            throw new IllegalArgumentException("Expected a triangulated face");
                        }
                    }
                }
            }
        } catch (RuntimeException e) {
            throw new IOException("Malformed statue OBJ at line " + lineNumber, e);
        }
        if (vertices.isEmpty()) throw new IOException("Statue OBJ contains no triangles");
        return new StatueMesh(vertices.toFloatArray());
    }

    private static void append(FloatArrayList output, FloatArrayList source, int index, int size) {
        int count = source.size() / size;
        int start = index < 0 ? count + index : index - 1;
        if (start < 0 || start >= count) throw new IllegalArgumentException("Invalid OBJ index " + index);
        for (int i = 0; i < size; i++) output.add(source.getFloat(start * size + i));
    }
}
