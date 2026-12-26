package team.spark108.models;

import cpw.mods.fml.relauncher.FMLInjectionData;
import java.lang.reflect.Field;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import org.junit.Test;
import org.junit.Rule;
import org.junit.rules.TemporaryFolder;
import ru.spark108.core.ConfigManager;
import ru.spark108.core.ConfigTestAccess;
import ru.spark108.core.ConfigurationSection;

import static org.junit.Assert.*;

public class ModelsConfigTest {
    @Rule public TemporaryFolder folder = new TemporaryFolder();

    @Test
    public void importsOnceAndUsesCoreForResetAndReload() throws Exception {
        Path root = folder.getRoot().toPath();
        Path legacy = root.resolve("spark108models.cfg");
        Path target = root.resolve("spark108/models/config.json");
        ModelsConfig.migrate(legacy, target);
        assertFalse(Files.exists(target));
        byte[] source = "general {\n    B:disableCrafting=true\n}\n".getBytes(StandardCharsets.UTF_8);
        Files.write(legacy, source);
        ConfigTestAccess.initialize(root);
        // Forge resolves configuration paths against the game directory set by LaunchWrapper.
        Field home = FMLInjectionData.class.getDeclaredField("minecraftHome");
        home.setAccessible(true);
        Object previous = home.get(null);
        try {
            home.set(null, root.toFile());
            ModelsConfig.register(legacy.toFile());
        } finally {
            home.set(null, previous);
        }
        ConfigurationSection section = ConfigManager.get("models");
        assertFalse(ModelsConfig.craftingEnabled());
        assertArrayEquals(source, Files.readAllBytes(legacy));

        ConfigTestAccess.reset(section, "disableCrafting");
        ModelsConfig.migrate(legacy, target);
        ConfigTestAccess.reload(section);
        assertTrue(ModelsConfig.craftingEnabled());
        Files.write(target, "{\"disableCrafting\":true}".getBytes(StandardCharsets.UTF_8));
        ConfigTestAccess.reload(section);
        assertFalse(ModelsConfig.craftingEnabled());
    }
}
