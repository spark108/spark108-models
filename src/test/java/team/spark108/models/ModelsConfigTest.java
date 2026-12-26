package team.spark108.models;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import ru.spark108.core.ConfigManager;
import ru.spark108.core.ConfigTestAccess;
import ru.spark108.core.ConfigurationSection;

import static org.junit.jupiter.api.Assertions.*;

class ModelsConfigTest {
    @Test
    void importsOnceAndUsesCoreForResetAndReload(@TempDir Path root) throws IOException {
        Path legacy = root.resolve("spark108models-startup.toml");
        Path target = root.resolve("spark108/models/config.json");
        ModelsConfig.migrate(legacy, target);
        assertFalse(Files.exists(target));
        byte[] source = "# Old config\ndisableCrafting = true # disable all recipes\n".getBytes(StandardCharsets.UTF_8);
        Files.write(legacy, source);
        ConfigTestAccess.initialize(root);
        ModelsConfig.register(root);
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
