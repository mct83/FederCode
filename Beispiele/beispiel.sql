-- Beispiel-Abfrage
SELECT k.name, COUNT(*) AS anzahl
FROM kunden k
JOIN auftraege a ON a.kunde_id = k.id
WHERE a.datum >= '2026-01-01'
GROUP BY k.name
ORDER BY anzahl DESC;
