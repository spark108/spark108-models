package team.spark108.models;

import cpw.mods.fml.common.Mod;
import cpw.mods.fml.common.SidedProxy;
import cpw.mods.fml.common.event.FMLInitializationEvent;
import cpw.mods.fml.common.event.FMLPreInitializationEvent;
import cpw.mods.fml.common.registry.GameRegistry;
import cpw.mods.fml.relauncher.Side;
import cpw.mods.fml.relauncher.SideOnly;
import net.minecraft.block.Block;
import net.minecraft.creativetab.CreativeTabs;
import net.minecraft.init.Blocks;
import net.minecraft.init.Items;
import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraftforge.common.config.Configuration;

@Mod(modid = SparkModels.ID, name = "Spark108 Models", version = "@VERSION@", acceptedMinecraftVersions = "[1.7.10]")
public final class SparkModels {
    public static final String ID = "spark108models";

    @SidedProxy(clientSide = "team.spark108.models.client.ClientProxy",
                serverSide = "team.spark108.models.SparkModels$CommonProxy")
    public static CommonProxy proxy;

    public static class CommonProxy {
        public void registerRenderer() {}
    }

    private boolean disableCrafting;
    private Block dragon;
    private Block blossom;
    private Block kanna;
    private Block tohru;
    private Block tohruSmile;
    private final CreativeTabs modelsTab = new CreativeTabs(ID) {
        @Override
        @SideOnly(Side.CLIENT)
        public Item getTabIconItem() {
            return Item.getItemFromBlock(dragon);
        }
    };

    @Mod.EventHandler
    public void preInit(FMLPreInitializationEvent event) {
        Configuration config = new Configuration(event.getSuggestedConfigurationFile());
        disableCrafting = config.getBoolean("disableCrafting", Configuration.CATEGORY_GENERAL, false,
                "Отключить крафт всех моделей Spark108 Models. Требуется перезапуск.");
        if (config.hasChanged()) config.save();

        dragon = registerStatue(StatueType.FROST_DRAGON);
        blossom = registerStatue(StatueType.VIOLET_BLOSSOM);
        kanna = registerStatue(StatueType.KANNA);
        tohru = registerStatue(StatueType.TOHRU);
        tohruSmile = registerStatue(StatueType.TOHRU_SMILE);
        // Keep the original tile ID so existing statues survive upgrades.
        GameRegistry.registerTileEntity(StatueTile.class, ID + ":" + StatueType.FROST_DRAGON.id);
    }

    private Block registerStatue(StatueType type) {
        Block block = new StatueBlock(type).setCreativeTab(modelsTab);
        GameRegistry.registerBlock(block, StatueItem.class, type.id);
        return block;
    }

    @Mod.EventHandler
    public void init(FMLInitializationEvent event) {
        if (!disableCrafting) registerRecipes();
        proxy.registerRenderer();
    }

    private void registerRecipes() {
        GameRegistry.addRecipe(new ItemStack(dragon), "LQL", "SDS", "QSQ",
                'L', new ItemStack(Items.dye, 1, 4), 'Q', Items.quartz,
                'S', Blocks.snow, 'D', Items.diamond);
        GameRegistry.addRecipe(new ItemStack(blossom), "PGP", "ODO", "GOG",
                'P', new ItemStack(Items.dye, 1, 5), 'G', Items.gold_ingot,
                'O', Blocks.obsidian, 'D', Items.diamond);
        GameRegistry.addRecipe(new ItemStack(kanna), "PQP", "SDS", "QSQ",
                'P', new ItemStack(Items.dye, 1, 9), 'Q', Items.quartz,
                'S', Blocks.snow, 'D', Items.diamond);
        GameRegistry.addRecipe(new ItemStack(tohru), "OGO", "QDQ", "QEQ",
                'O', new ItemStack(Items.dye, 1, 14), 'G', Items.gold_ingot,
                'Q', Items.quartz, 'D', Items.diamond, 'E', Items.emerald);
        GameRegistry.addShapelessRecipe(new ItemStack(tohruSmile), new ItemStack(tohru));
        GameRegistry.addShapelessRecipe(new ItemStack(tohru), new ItemStack(tohruSmile));
    }
}
