package team.spark108.models;

import java.io.File;
import java.io.IOException;
import java.io.UncheckedIOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;
import net.minecraftforge.common.config.Configuration;
import ru.spark108.core.ConfigManager;
import ru.spark108.core.ConfigurationSection;

final class ModelsConfig {
    private static final String KEY = "disableCrafting";
    private static final ConfigurationSection CONFIG = new ConfigurationSection("models").add(KEY, false);

    private ModelsConfig() {}

    static void register(File suggestedFile) {
        Path legacy = suggestedFile.toPath();
        Path directory = legacy.getParent();
        try {
            migrate(legacy, directory.resolve("spark108/models/config.json"));
        } catch (IOException failure) {
            throw new UncheckedIOException("Не удалось перенести настройки из " + legacy, failure);
        }
        ConfigManager.register(CONFIG);
    }

    static void migrate(Path legacy, Path target) throws IOException {
        if (Files.exists(target) || !Files.isRegularFile(legacy)) return;
        Configuration config = new Configuration(legacy.toFile());
        boolean disabled = config.getBoolean(KEY, Configuration.CATEGORY_GENERAL, false, "");
        Files.createDirectories(target.getParent());
        Files.write(target, ("{\"disableCrafting\": " + disabled + "}\n").getBytes(StandardCharsets.UTF_8),
                StandardOpenOption.CREATE_NEW);
    }

    static boolean craftingEnabled() {
        return !CONFIG.get(KEY, Boolean.class);
    }
}
