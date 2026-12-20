package team.spark108.models.client;

import cpw.mods.fml.client.registry.ClientRegistry;
import cpw.mods.fml.common.registry.GameRegistry;
import net.minecraft.client.Minecraft;
import net.minecraft.client.resources.IReloadableResourceManager;
import net.minecraftforge.client.MinecraftForgeClient;
import team.spark108.models.SparkModels;
import team.spark108.models.StatueTile;
import team.spark108.models.StatueType;

public final class ClientProxy extends SparkModels.CommonProxy {
    @Override
    public void registerRenderer() {
        StatueRenderer renderer = new StatueRenderer();
        ClientRegistry.bindTileEntitySpecialRenderer(StatueTile.class, renderer);
        ((IReloadableResourceManager) Minecraft.getMinecraft().getResourceManager()).registerReloadListener(renderer);
        for (StatueType type : StatueType.values()) {
            MinecraftForgeClient.registerItemRenderer(GameRegistry.findItem(SparkModels.ID, type.id),
                    new StatueItemRenderer(type, renderer));
        }
    }
}
