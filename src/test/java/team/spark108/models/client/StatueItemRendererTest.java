package team.spark108.models.client;

import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.resources.model.BakedModel;
import net.minecraft.world.item.ItemDisplayContext;
import net.neoforged.neoforge.client.model.BakedModelWrapper;
import org.junit.jupiter.api.Test;

import static net.minecraft.world.item.ItemDisplayContext.*;
import static org.junit.jupiter.api.Assertions.*;
import static team.spark108.models.client.StatueLod.*;

class StatueItemRendererTest {
    @Test
    void handAndGroundUseMeshesButGuiAndFramesKeepSprites() {
        assertTrue(usesMesh(FIRST_PERSON_LEFT_HAND));
        assertTrue(usesMesh(FIRST_PERSON_RIGHT_HAND));
        assertTrue(usesMesh(THIRD_PERSON_LEFT_HAND));
        assertTrue(usesMesh(THIRD_PERSON_RIGHT_HAND));
        assertTrue(usesMesh(GROUND));
        assertFalse(usesMesh(GUI));
        assertFalse(usesMesh(FIXED));
        assertFalse(usesMesh(HEAD));
        assertFalse(usesMesh(NONE));
    }

    @Test
    void handDetailDoesNotDependOnDistance() {
        assertSame(ORIGINAL, forItem(FIRST_PERSON_LEFT_HAND, true, 0));
        assertSame(LOD1, forItem(FIRST_PERSON_RIGHT_HAND, false, 0));
        assertSame(LOD1, forItem(THIRD_PERSON_RIGHT_HAND, true, 256));
        assertSame(LOD2, forItem(THIRD_PERSON_LEFT_HAND, false, 1));
    }

    @Test
    void droppedDetailChangesAtEightBlocks() {
        assertSame(LOD1, forItem(GROUND, true, Math.nextDown(64.0)));
        assertSame(LOD2, forItem(GROUND, true, 64));
        assertSame(LOD2, forItem(GROUND, false, 0));
        assertSame(LOD2, forItem(GROUND, false, 10000));
    }

    @Test
    void onlyFirstCopyOfEachDroppedStackUsesTheRenderer() {
        BakedModel model = new BakedModelWrapper<BakedModel>(null) {
            @Override
            public BakedModel applyTransform(ItemDisplayContext context, PoseStack poses, boolean leftHand) {
                return this;
            }
        };
        for (int entity = 0; entity < 2; entity++) {
            var stack = new StatueItemModel.DroppedStack(model);
            assertTrue(stack.isGui3d());
            assertSame(model, stack.applyTransform(GROUND, null, false));
            for (int copy = 1; copy < 5; copy++) {
                BakedModel hidden = stack.applyTransform(GROUND, null, false);
                assertFalse(hidden.isCustomRenderer());
                assertTrue(hidden.getRenderPasses(null, false).isEmpty());
            }
        }
    }
}
