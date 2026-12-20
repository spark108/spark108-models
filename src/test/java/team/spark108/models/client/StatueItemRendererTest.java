package team.spark108.models.client;

import net.minecraft.client.renderer.entity.RenderItem;
import net.minecraftforge.client.IItemRenderer;
import org.junit.Test;
import team.spark108.models.StatueType;

import static net.minecraftforge.client.IItemRenderer.ItemRenderType.*;
import static net.minecraftforge.client.IItemRenderer.ItemRendererHelper.*;
import static org.junit.Assert.*;

public class StatueItemRendererTest {
    @Test
    public void heldItemsKeepBlockTransformsAndInventoryKeepsSprites() {
        StatueRenderer models = new StatueRenderer();
        for (StatueType statue : StatueType.values()) {
            IItemRenderer renderer = new StatueItemRenderer(statue, models);
            assertTrue(renderer.handleRenderType(null, EQUIPPED_FIRST_PERSON));
            assertTrue(renderer.handleRenderType(null, EQUIPPED));
            assertTrue(renderer.shouldUseRenderHelper(EQUIPPED_FIRST_PERSON, null, EQUIPPED_BLOCK));
            assertTrue(renderer.shouldUseRenderHelper(EQUIPPED, null, BLOCK_3D));
            assertFalse(renderer.handleRenderType(null, INVENTORY));
            assertFalse(renderer.handleRenderType(null, FIRST_PERSON_MAP));
            assertFalse(renderer.shouldUseRenderHelper(INVENTORY, null, BLOCK_3D));
        }
    }

    @Test
    public void droppedItemsBobAndRotateWithoutDuplicatingTheMesh() {
        for (StatueType statue : StatueType.values()) {
            IItemRenderer renderer = new StatueItemRenderer(statue, new StatueRenderer());
            assertTrue(renderer.handleRenderType(null, ENTITY));
            assertTrue(renderer.shouldUseRenderHelper(ENTITY, null, ENTITY_BOBBING));
            assertTrue(renderer.shouldUseRenderHelper(ENTITY, null, ENTITY_ROTATION));
            assertFalse(renderer.shouldUseRenderHelper(ENTITY, null, BLOCK_3D));
            assertFalse(renderer.shouldUseRenderHelper(ENTITY, null, EQUIPPED_BLOCK));
        }
    }

    @Test
    public void itemFramesKeepTheirSprites() {
        IItemRenderer renderer = new StatueItemRenderer(StatueType.FROST_DRAGON, new StatueRenderer());
        boolean previous = RenderItem.renderInFrame;
        try {
            RenderItem.renderInFrame = true;
            assertFalse(renderer.handleRenderType(null, ENTITY));
        } finally {
            RenderItem.renderInFrame = previous;
        }
    }
}
