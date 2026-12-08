package com.learnink.exam;

import org.springframework.core.io.ClassPathResource;
import org.springframework.stereotype.Component;

import java.io.IOException;
import java.io.InputStream;
import java.io.UncheckedIOException;
import java.nio.charset.StandardCharsets;
import java.util.Collections;
import java.util.LinkedHashSet;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** Noms des tables d'examen de chaque source de données, lus dans le script de création. */
@Component
public class ExamCatalog {

    private static final Pattern CREATE_TABLE = Pattern.compile("CREATE TABLE\\s+(\\w+)", Pattern.CASE_INSENSITIVE);

    private final ExamProperties properties;
    private final Map<Integer, Set<String>> tables = new ConcurrentHashMap<>();

    public ExamCatalog(ExamProperties properties) {
        this.properties = properties;
    }

    public ExamProperties.Dataset dataset(int datasource) {
        return properties.datasets().get(datasource);
    }

    /** Tables d'examen de la source (en minuscules), vide si la source n'a pas de sujet. */
    public Set<String> tables(int datasource) {
        return tables.computeIfAbsent(datasource, this::load);
    }

    public boolean isExamTable(int datasource, String table) {
        return tables(datasource).contains(table.toLowerCase(Locale.ROOT));
    }

    private Set<String> load(int datasource) {
        ExamProperties.Dataset dataset = dataset(datasource);
        if (dataset == null) {
            return Set.of();
        }
        ClassPathResource schema = new ClassPathResource("sandbox/examen/" + dataset.name() + "/schema.sql");
        if (!schema.exists()) {
            return Set.of();
        }
        try (InputStream input = schema.getInputStream()) {
            Matcher matcher = CREATE_TABLE.matcher(new String(input.readAllBytes(), StandardCharsets.UTF_8));
            Set<String> names = new LinkedHashSet<>();
            while (matcher.find()) {
                names.add(matcher.group(1).toLowerCase(Locale.ROOT));
            }
            return Collections.unmodifiableSet(names);
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
    }
}
