package com.learnink.exam;

import com.learnink.common.ResourceNotFoundException;
import com.learnink.grading.ExecutionErrorAdvisor;
import com.learnink.query.QueryEngine;
import com.learnink.query.QueryExecutionException;
import com.learnink.query.QueryExecutionStrategyRegistry;
import com.learnink.query.QueryRejectedException;
import com.learnink.query.QueryResult;
import com.learnink.query.QueryTarget;
import com.learnink.query.SchemaDescription;
import com.learnink.query.sql.SandboxProperties;
import com.learnink.security.AuthenticatedUser;
import com.learnink.submission.SubmissionDtos.QueryResultDto;
import jakarta.validation.Valid;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

/**
 * Onglet « Examen » : requêtes SQL libres (lecture seule, sans note) sur les tables du sujet d'examen,
 * chargées dans la base de la source de données de l'utilisateur.
 */
@RestController
@RequestMapping("/api/exam")
public class ExamController {

    public record ExamDto(boolean enabled, String title, SchemaDescription schema) {
    }

    public record ExamQueryRequest(@NotBlank @Size(max = 10_000) String query) {
    }

    /** Soit un résultat, soit une erreur accompagnée de conseils. */
    public record ExamQueryResult(QueryResultDto result, String error, List<String> hints) {
    }

    private final ExamProperties properties;
    private final ExamCatalog catalog;
    private final QueryExecutionStrategyRegistry strategies;
    private final ExecutionErrorAdvisor errorAdvisor;
    private final SandboxProperties limits;

    public ExamController(ExamProperties properties, ExamCatalog catalog, QueryExecutionStrategyRegistry strategies,
                          ExecutionErrorAdvisor errorAdvisor, SandboxProperties limits) {
        this.properties = properties;
        this.catalog = catalog;
        this.strategies = strategies;
        this.errorAdvisor = errorAdvisor;
        this.limits = limits;
    }

    @GetMapping
    public ExamDto exam(@AuthenticationPrincipal AuthenticatedUser user) {
        ExamProperties.Dataset dataset = catalog.dataset(user.datasource());
        if (!properties.enabled() || dataset == null || catalog.tables(user.datasource()).isEmpty()) {
            return new ExamDto(false, null, null);
        }
        SchemaDescription full = strategies.get(QueryEngine.SQL).describeSchema(QueryTarget.of(user));
        List<SchemaDescription.Table> tables = full.tables().stream()
                .filter(table -> catalog.isExamTable(user.datasource(), table.name()))
                .toList();
        return new ExamDto(true, dataset.title(), new SchemaDescription(tables));
    }

    @PostMapping("/query")
    public ExamQueryResult query(@AuthenticationPrincipal AuthenticatedUser user, @Valid @RequestBody ExamQueryRequest request) {
        if (!properties.enabled() || catalog.dataset(user.datasource()) == null) {
            throw new ResourceNotFoundException("Aucun examen n'est ouvert pour votre jeu de données.");
        }
        try {
            QueryResult result = strategies.get(QueryEngine.SQL).execute(request.query(), QueryTarget.of(user));
            List<List<Object>> displayed = result.rows().stream().limit(limits.maxDisplayedRows()).toList();
            return new ExamQueryResult(new QueryResultDto(result.columns(), displayed, result.rowCount(), result.truncated(),
                    Math.round(result.executionTimeNanos() / 10_000.0) / 100.0, null), null, List.of());
        } catch (QueryRejectedException | QueryExecutionException e) {
            return new ExamQueryResult(null, e.getMessage(), errorAdvisor.adviceFor(e.getMessage()));
        }
    }
}
