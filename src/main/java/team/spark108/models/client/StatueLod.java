package team.spark108.models.client;

import net.minecraft.world.item.ItemDisplayContext;

enum StatueLod {
    ORIGINAL(""),
    LOD1("_lod1"),
    LOD2("_lod2");

    final String suffix;

    StatueLod(String suffix) {
        this.suffix = suffix;
    }

    static boolean usesMesh(ItemDisplayContext context) {
        return context.firstPerson() || context == ItemDisplayContext.GROUND
                || context == ItemDisplayContext.THIRD_PERSON_LEFT_HAND
                || context == ItemDisplayContext.THIRD_PERSON_RIGHT_HAND;
    }

    static StatueLod forItem(ItemDisplayContext context, boolean fancy, double distanceSq) {
        if (context == ItemDisplayContext.GROUND) return fancy && distanceSq < 8 * 8 ? LOD1 : LOD2;
        if (context.firstPerson()) return fancy ? ORIGINAL : LOD1;
        return fancy ? LOD1 : LOD2;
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
