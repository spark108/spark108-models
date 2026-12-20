package team.spark108.models.client;

enum StatueLod {
    ORIGINAL(""),
    LOD1("_lod1"),
    LOD2("_lod2");

    final String suffix;

    StatueLod(String suffix) {
        this.suffix = suffix;
    }

    // A null result skips the statue before any GL state is touched.
    static StatueLod select(boolean fancy, double distanceSq) {
        if (fancy) {
            if (distanceSq < 16 * 16) return ORIGINAL;
            if (distanceSq < 32 * 32) return LOD1;
            return distanceSq < 64 * 64 ? LOD2 : null;
        }
        if (distanceSq < 8 * 8) return LOD1;
        return distanceSq < 32 * 32 ? LOD2 : null;
    }
}
