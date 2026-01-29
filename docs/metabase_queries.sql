-- Jogos do dia com confiança
SELECT
  l.name AS league,
  f.kickoff_at,
  th.name AS home_team,
  ta.name AS away_team,
  p.confidence
FROM fixtures f
JOIN leagues l ON l.id = f.league_id
JOIN teams th ON th.id = f.home_team_id
JOIN teams ta ON ta.id = f.away_team_id
LEFT JOIN predictions p ON p.fixture_id = f.id
ORDER BY f.kickoff_at;

-- Probabilidades 1X2
SELECT
  f.id AS fixture_id,
  p.prob_json -> '1x2' ->> 'home' AS home_prob,
  p.prob_json -> '1x2' ->> 'draw' AS draw_prob,
  p.prob_json -> '1x2' ->> 'away' AS away_prob
FROM predictions p
JOIN fixtures f ON f.id = p.fixture_id;

-- Alertas enviados
SELECT
  a.created_at,
  a.channel,
  a.payload_json ->> 'fixture_id' AS fixture_id,
  a.payload_json -> 'teams' AS teams
FROM alerts_sent a
ORDER BY a.created_at DESC;
