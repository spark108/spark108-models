package team.spark108.models.client;

import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.BlockEntityWithoutLevelRenderer;
import net.minecraft.client.renderer.ShaderInstance;
import net.minecraft.client.resources.model.ModelResourceLocation;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import net.neoforged.neoforge.client.event.ModelEvent;
import net.neoforged.neoforge.client.event.RegisterClientReloadListenersEvent;
import net.neoforged.neoforge.client.event.RegisterShadersEvent;
import net.neoforged.neoforge.client.extensions.common.IClientItemExtensions;
import net.neoforged.neoforge.client.extensions.common.RegisterClientExtensionsEvent;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.GameShuttingDownEvent;
import team.spark108.models.SparkModels;
import team.spark108.models.StatueType;

import java.io.IOException;

@EventBusSubscriber(modid = SparkModels.ID, value = Dist.CLIENT, bus = EventBusSubscriber.Bus.MOD)
public final class StatueClient {
    private static final StatueModels MODELS = new StatueModels();

    private StatueClient() {}

    @SubscribeEvent
    public static void registerReloadListener(RegisterClientReloadListenersEvent event) {
        event.registerReloadListener(MODELS);
        NeoForge.EVENT_BUS.addListener((GameShuttingDownEvent shutdown) -> Minecraft.getInstance().execute(MODELS::clear));
    }

    @SubscribeEvent
    public static void registerShaders(RegisterShadersEvent event) throws IOException {
        event.registerShader(new ShaderInstance(event.getResourceProvider(), StatueModels.resource("statue"),
                StatueModels.FORMAT), MODELS::setShader);
    }

    @SubscribeEvent
    public static void registerRenderers(EntityRenderersEvent.RegisterRenderers event) {
        event.registerBlockEntityRenderer(SparkModels.STATUE_TILE.get(), context -> new StatueRenderer(MODELS));
    }

    @SubscribeEvent
    public static void registerItems(RegisterClientExtensionsEvent event) {
        IClientItemExtensions extension = new IClientItemExtensions() {
            private StatueItemRenderer renderer;

            @Override
            public BlockEntityWithoutLevelRenderer getCustomRenderer() {
                if (renderer == null) renderer = new StatueItemRenderer(Minecraft.getInstance(), MODELS);
                return renderer;
            }
        };
        SparkModels.ITEMS.values().forEach(item -> event.registerItem(extension, item.get()));
    }

    @SubscribeEvent
    public static void wrapInventoryModels(ModelEvent.ModifyBakingResult event) {
        for (StatueType type : StatueType.values()) {
            ModelResourceLocation id = ModelResourceLocation.inventory(StatueModels.resource(type.id));
            event.getModels().computeIfPresent(id, (key, sprite) -> new StatueItemModel(sprite));
        }
    }
}
