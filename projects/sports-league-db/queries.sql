

USE soccer_league_db;

CREATE OR REPLACE VIEW goal_credit AS
SELECT
  g.goal_num,
  g.match_num,
  g.scorer_num,
  g.assist_num,
  g.minute,
  g.is_own_goal,
  CASE
    WHEN g.is_own_goal = TRUE THEN
      CASE WHEN p.team_num = m.home_team_num THEN m.away_team_num
           ELSE m.home_team_num END
    ELSE p.team_num
  END AS credited_team_num
FROM goal g
JOIN player p ON p.player_num = g.scorer_num
JOIN matches m ON m.match_num = g.match_num;

CREATE OR REPLACE VIEW match_score AS
SELECT
  m.match_num,
  m.home_team_num,
  m.away_team_num,
  COUNT(CASE WHEN gc.credited_team_num = m.home_team_num THEN 1 END) AS home_goals,
  COUNT(CASE WHEN gc.credited_team_num = m.away_team_num THEN 1 END) AS away_goals
FROM matches m
LEFT JOIN goal_credit gc ON gc.match_num = m.match_num
WHERE m.status = 'played'
GROUP BY m.match_num, m.home_team_num, m.away_team_num;

SELECT
  m.match_num,
  m.match_date,
  m.kickoff_time,
  ht.team_name AS home_team,
  aw.team_name AS away_team,
  v.venue_name
FROM matches m
JOIN team  ht ON ht.team_num = m.home_team_num
JOIN team  aw ON aw.team_num = m.away_team_num
JOIN venue v  ON v.venue_num = m.venue_num
WHERE m.status = 'scheduled'
ORDER BY m.match_date, m.kickoff_time, m.match_num;

SELECT
  m.match_num,
  m.match_date,
  ht.team_name AS home_team,
  aw.team_name AS away_team,
  ms.home_goals,
  ms.away_goals
FROM match_score ms
JOIN matches m ON m.match_num = ms.match_num
JOIN team ht   ON ht.team_num = m.home_team_num
JOIN team aw   ON aw.team_num = m.away_team_num
ORDER BY m.match_date, m.match_num;

WITH team_results AS (
  SELECT home_team_num AS team_num, home_goals AS gf, away_goals AS ga FROM match_score
  UNION ALL
  SELECT away_team_num, away_goals, home_goals FROM match_score
)
SELECT
  t.team_name,
  COUNT(*)                    AS played,
  SUM(r.gf > r.ga)            AS wins,
  SUM(r.gf = r.ga)            AS draws,
  SUM(r.gf < r.ga)            AS losses,
  3 * SUM(r.gf > r.ga) + SUM(r.gf = r.ga) AS points,
  SUM(r.gf)                   AS goals_for,
  SUM(r.ga)                   AS goals_against,
  SUM(r.gf) - SUM(r.ga)       AS goal_difference
FROM team_results r
JOIN team t ON t.team_num = r.team_num
GROUP BY t.team_num, t.team_name
ORDER BY points DESC, goal_difference DESC, t.team_name;

SELECT
  t.team_name,
  COUNT(*) AS goals
FROM goal_credit gc
JOIN team t ON t.team_num = gc.credited_team_num
GROUP BY t.team_num, t.team_name
HAVING COUNT(*) >= 10
ORDER BY goals DESC, t.team_name;

SELECT
  r.referee_num,
  r.first_name,
  r.last_name,
  COUNT(*) AS matches_worked
FROM match_referee mr
JOIN referee r ON r.referee_num = mr.referee_num
JOIN matches m ON m.match_num = mr.match_num
WHERE m.status = 'played'
GROUP BY r.referee_num, r.first_name, r.last_name
HAVING COUNT(*) >= 3
ORDER BY matches_worked DESC, r.last_name, r.first_name;

WITH player_goals AS (
  SELECT
    p.team_num,
    p.player_num,
    p.first_name,
    p.last_name,
    COUNT(gc.goal_num) AS goals
  FROM player p
  LEFT JOIN goal_credit gc
    ON gc.scorer_num = p.player_num
   AND gc.is_own_goal = FALSE
  GROUP BY p.team_num, p.player_num, p.first_name, p.last_name
)
SELECT
  t.team_name,
  pg.first_name,
  pg.last_name,
  pg.goals,
  RANK() OVER (PARTITION BY pg.team_num ORDER BY pg.goals DESC) AS rank_in_team
FROM player_goals pg
JOIN team t ON t.team_num = pg.team_num
ORDER BY t.team_name, rank_in_team, pg.last_name;

WITH team_matches AS (
  SELECT home_team_num AS team_num, match_num, match_date, kickoff_time,
         away_team_num AS opponent_num, 'home' AS side
  FROM matches
  WHERE status = 'played'
  UNION ALL
  SELECT away_team_num, match_num, match_date, kickoff_time,
         home_team_num, 'away'
  FROM matches
  WHERE status = 'played'
),
ranked AS (
  SELECT
    tm.*,
    ROW_NUMBER() OVER (PARTITION BY tm.team_num
                       ORDER BY tm.match_date DESC, tm.kickoff_time DESC) AS rn
  FROM team_matches tm
)
SELECT
  t.team_name,
  r.rn,
  r.match_num,
  r.match_date,
  r.side,
  o.team_name AS opponent
FROM ranked r
JOIN team t ON t.team_num = r.team_num
JOIN team o ON o.team_num = r.opponent_num
WHERE r.rn <= 2
ORDER BY t.team_name, r.rn;

SELECT
  p.player_num,
  p.first_name,
  p.last_name,
  t.team_name
FROM player p
JOIN team t ON t.team_num = p.team_num
WHERE NOT EXISTS (
  SELECT 1
  FROM goal g
  WHERE g.scorer_num = p.player_num
    AND g.is_own_goal = FALSE
)
ORDER BY t.team_name, p.last_name, p.first_name;

SELECT
  v.venue_num,
  v.venue_name,
  v.capacity
FROM venue v
LEFT JOIN matches m ON m.venue_num = v.venue_num
WHERE m.match_num IS NULL
ORDER BY v.venue_num;

START TRANSACTION;

SELECT
  (SELECT COUNT(*) FROM player
   WHERE team_num = 8) AS players_before,
  (SELECT COUNT(*) FROM matches
   WHERE home_team_num = 8 OR away_team_num = 8) AS matches_before;

DELETE FROM matches
WHERE home_team_num = 8 OR away_team_num = 8;

DELETE FROM team
WHERE team_num = 8;

SELECT
  (SELECT COUNT(*) FROM player
   WHERE team_num = 8) AS players_after,
  (SELECT COUNT(*) FROM matches
   WHERE home_team_num = 8 OR away_team_num = 8) AS matches_after;

ROLLBACK;

START TRANSACTION;

SELECT match_num, venue_num AS venue_before
FROM matches
WHERE match_num = 49;

UPDATE matches m
LEFT JOIN matches c
  ON c.venue_num = 4
  AND c.match_date = m.match_date
  AND c.kickoff_time = m.kickoff_time

SET m.venue_num = 4

WHERE m.match_num = 49
  AND m.status = 'scheduled'
  AND m.venue_num = 1
  AND c.match_num IS NULL;

SELECT match_num, venue_num AS venue_after
FROM matches
WHERE match_num = 49;

COMMIT;

SELECT
  p.player_num,
  p.first_name,
  p.last_name,
  t.team_name,
  COUNT(*) AS appearances,
  SUM(pl.is_starter) AS starts,
  SUM(pl.minutes_played) AS total_minutes
FROM plays pl
JOIN player p ON p.player_num = pl.player_num
JOIN team t ON t.team_num = p.team_num
GROUP BY p.player_num, p.first_name, p.last_name, t.team_name
HAVING COUNT(*) >= 5
ORDER BY total_minutes DESC, p.last_name, p.first_name;
