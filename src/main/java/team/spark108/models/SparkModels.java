package team.spark108.models;

import com.mojang.serialization.MapCodec;
import java.util.EnumMap;
import java.util.Map;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModContainer;
import net.neoforged.fml.common.Mod;
import net.neoforged.fml.config.ModConfig;
import net.neoforged.neoforge.common.ModConfigSpec;
import net.neoforged.neoforge.common.conditions.ICondition;
import net.neoforged.neoforge.registries.DeferredBlock;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;
import net.neoforged.neoforge.registries.NeoForgeRegistries;

@Mod(SparkModels.ID)
public final class SparkModels {
    public static final String ID = "spark108models";

    private static final DeferredRegister.Blocks BLOCK_REGISTRY = DeferredRegister.createBlocks(ID);
    private static final DeferredRegister.Items ITEM_REGISTRY = DeferredRegister.createItems(ID);
    private static final DeferredRegister<BlockEntityType<?>> TILES =
            DeferredRegister.create(Registries.BLOCK_ENTITY_TYPE, ID);
    private static final DeferredRegister<CreativeModeTab> TABS =
            DeferredRegister.create(Registries.CREATIVE_MODE_TAB, ID);
    private static final DeferredRegister<MapCodec<? extends ICondition>> CONDITIONS =
            DeferredRegister.create(NeoForgeRegistries.Keys.CONDITION_CODECS, ID);

    public static final Map<StatueType, DeferredBlock<StatueBlock>> BLOCKS = new EnumMap<>(StatueType.class);
    public static final Map<StatueType, DeferredItem<StatueItem>> ITEMS = new EnumMap<>(StatueType.class);
    public static final DeferredHolder<BlockEntityType<?>, BlockEntityType<StatueTile>> STATUE_TILE =
            TILES.register("frost_dragon", () -> BlockEntityType.Builder.of(StatueTile::new,
                    BLOCKS.values().stream().map(DeferredBlock::get).toArray(Block[]::new)).build(null));

    private static final ModConfigSpec.Builder CONFIG = new ModConfigSpec.Builder();
    private static final ModConfigSpec.BooleanValue DISABLE_CRAFTING = CONFIG
            .comment("Отключить крафт всех статуй, включая обмен поз. Требуется перезапуск.")
            .define("disableCrafting", false);

    public SparkModels(IEventBus modBus, ModContainer container) {
        container.registerConfig(ModConfig.Type.STARTUP, CONFIG.build());
        for (StatueType type : StatueType.values()) {
            DeferredBlock<StatueBlock> block = BLOCK_REGISTRY.register(type.id, () -> new StatueBlock(type));
            BLOCKS.put(type, block);
            ITEMS.put(type, ITEM_REGISTRY.register(type.id, () -> new StatueItem(block.get())));
        }
        CONDITIONS.register("crafting_enabled", () -> CraftingEnabled.CODEC);
        TABS.register("statues", () -> CreativeModeTab.builder()
                .title(Component.translatable("itemGroup.spark108models"))
                .icon(() -> new ItemStack(ITEMS.get(StatueType.FROST_DRAGON).get()))
                .displayItems((params, output) -> ITEMS.values().forEach(item -> output.accept(item.get())))
                .build());
        BLOCK_REGISTRY.register(modBus);
        ITEM_REGISTRY.register(modBus);
        TILES.register(modBus);
        CONDITIONS.register(modBus);
        TABS.register(modBus);
    }

    private record CraftingEnabled() implements ICondition {
        static final MapCodec<CraftingEnabled> CODEC = MapCodec.unit(new CraftingEnabled());

        @Override
        public boolean test(IContext context) {
            return !DISABLE_CRAFTING.get();
        }

        @Override
        public MapCodec<CraftingEnabled> codec() {
            return CODEC;
        }
    }
}
