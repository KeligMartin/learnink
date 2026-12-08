package com.learnink.exam;

import org.springframework.boot.context.properties.ConfigurationProperties;

import java.util.Map;

/**
 * Onglet « Examen » : chaque source de données a son sujet, dont les tables sont décrites par
 * {@code classpath:sandbox/examen/{name}/schema.sql} et chargées dans la même base que le jeu de données.
 *
 * @param enabled  affiche l'onglet (LEARNINK_EXAM_ENABLED)
 * @param datasets sujet d'examen de chaque source de données
 */
@ConfigurationProperties("learnink.exam")
public record ExamProperties(boolean enabled, Map<Integer, Dataset> datasets) {

    public ExamProperties {
        datasets = datasets == null ? Map.of() : datasets;
    }

    public record Dataset(String name, String title) {
    }
}
