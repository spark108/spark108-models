package team.spark108.models;

import com.electronwill.nightconfig.toml.TomlParser;
import java.io.IOException;
import java.io.UncheckedIOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;
import ru.spark108.core.ConfigManager;
import ru.spark108.core.ConfigurationSection;

final class ModelsConfig {
    private static final String KEY = "disableCrafting";
    private static final ConfigurationSection CONFIG = new ConfigurationSection("models").add(KEY, false);

    private ModelsConfig() {}

    static void register(Path directory) {
        Path legacy = directory.resolve("spark108models-startup.toml");
        try {
            migrate(legacy, directory.resolve("spark108/models/config.json"));
        } catch (IOException failure) {
            throw new UncheckedIOException("Не удалось перенести настройки из " + legacy, failure);
        }
        ConfigManager.register(CONFIG);
    }

    static void migrate(Path legacy, Path target) throws IOException {
        if (Files.exists(target) || !Files.isRegularFile(legacy)) return;
        boolean disabled = Boolean.TRUE.equals(new TomlParser().parse(Files.readString(legacy)).get(KEY));
        Files.createDirectories(target.getParent());
        Files.writeString(target, "{\"disableCrafting\": " + disabled + "}\n", StandardOpenOption.CREATE_NEW);
    }

    static boolean craftingEnabled() {
        return !CONFIG.get(KEY, Boolean.class);
    }
}
