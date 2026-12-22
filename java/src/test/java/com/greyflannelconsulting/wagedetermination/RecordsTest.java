package com.greyflannelconsulting.wagedetermination;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.ObjectNode;
import com.fasterxml.jackson.datatype.jsr310.JavaTimeModule;
import java.io.IOException;
import java.math.BigDecimal;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.LocalDate;
import org.junit.jupiter.api.Test;

class RecordsTest {
    private static final ObjectMapper MAPPER = new ObjectMapper().registerModule(new JavaTimeModule());

    /** The shared records, or the file named by RECORDS, for checking a whole published file. */
    private static Path recordsPath() {
        String path = System.getenv("RECORDS");
        return Path.of(path == null ? "../tests/records.jsonl" : path);
    }

    @Test
    void recordsRoundTrip() throws IOException {
        int count = 0;
        try (var lines = Files.lines(recordsPath())) {
            for (String line : (Iterable<String>) lines::iterator) {
                count++;
                var expected = MAPPER.readTree(line);
                // Published records leave out the default unit
                if (expected.get("wage") instanceof ObjectNode wage && !wage.has("unit")) {
                    wage.put("unit", "hour");
                }
                String written = MAPPER.writeValueAsString(MAPPER.readValue(line, WageDetermination.class));
                assertEquals(expected, MAPPER.readTree(written), "record " + count);
            }
        }
        assertNotEquals(0, count);
    }

    @Test
    void defaultsAreSetAndUnknownFieldsIgnored() throws IOException {
        var wage = MAPPER.readValue("{\"rate\": \"43.090\", \"fringe\": {}, \"added_later\": 1}", Wage.class);
        assertEquals(new BigDecimal("43.090"), wage.rate());
        assertEquals("USD", wage.currency());
        assertEquals(WageUnit.HOUR, wage.unit());
        var dates = MAPPER.readValue("{\"start_date\": \"2026-05-18\"}", DateRange.class);
        assertEquals(LocalDate.of(9999, 12, 31), dates.endDate());
    }

    @Test
    void verificationLevelsAreOrdered() {
        assertTrue(Verification.HAND_CHECKED.compareTo(Verification.SAMPLE_AUDITED) > 0);
    }

    @Test
    void invalidInputIsAnError() {
        assertInvalid("{\"start_date\": \"05/18/2026\"}", DateRange.class);
        assertInvalid("{\"end_date\": \"2026-05-18\"}", DateRange.class);
        assertInvalid("{\"holidays\": [\"Arbor Day\"]}", Fringe.class);
    }

    private static void assertInvalid(String json, Class<?> type) {
        assertThrows(JsonProcessingException.class, () -> MAPPER.readValue(json, type));
    }
}
