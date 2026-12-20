package team.spark108.models.client;

import cpw.mods.fml.client.registry.ClientRegistry;
import net.minecraft.client.Minecraft;
import net.minecraft.client.resources.IReloadableResourceManager;
import team.spark108.models.SparkModels;
import team.spark108.models.StatueTile;

public final class ClientProxy extends SparkModels.CommonProxy {
    @Override
    public void registerRenderer() {
        StatueRenderer renderer = new StatueRenderer();
        ClientRegistry.bindTileEntitySpecialRenderer(StatueTile.class, renderer);
        ((IReloadableResourceManager) Minecraft.getMinecraft().getResourceManager()).registerReloadListener(renderer);
    }
}
