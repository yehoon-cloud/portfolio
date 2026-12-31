

DROP DATABASE IF EXISTS soccer_league_db;
CREATE DATABASE soccer_league_db;
USE soccer_league_db;

CREATE TABLE team (
  team_num      INT          NOT NULL,
  team_name     VARCHAR(60)  NOT NULL,
  neighborhood  VARCHAR(60)  NOT NULL,
  year_joined   INT     NOT NULL,
  PRIMARY KEY (team_num),
  UNIQUE (team_name),
  CHECK (year_joined > 0 AND year_joined <= 2026)
);

CREATE TABLE player (
  player_num   INT              NOT NULL,
  team_num     INT              NOT NULL,
  first_name   VARCHAR(40)      NOT NULL,
  last_name    VARCHAR(40)      NOT NULL,
  d_o_b        DATE             NOT NULL,
  jersey_num   INT              NOT NULL,
  PRIMARY KEY (player_num),
  UNIQUE (team_num, jersey_num),
  FOREIGN KEY (team_num) REFERENCES team (team_num)
    ON DELETE CASCADE,
    CHECK (jersey_num BETWEEN 1 AND 99)
);

CREATE TABLE player_position (
  player_num     INT           NOT NULL,
  position_name  VARCHAR(20)   NOT NULL,
  PRIMARY KEY (player_num, position_name),
  FOREIGN KEY (player_num) REFERENCES player (player_num)
    ON DELETE CASCADE,
  CHECK (position_name IN ('goalkeeper', 'defender', 'midfielder', 'forward'))
);

CREATE TABLE zip_area (
  zip_code  CHAR(5)      NOT NULL,
  city      VARCHAR(60)  NOT NULL,
  PRIMARY KEY (zip_code)
);

CREATE TABLE venue (
  venue_num   INT           NOT NULL,
  venue_name  VARCHAR(60)   NOT NULL,
  street      VARCHAR(100)  NOT NULL,
  zip_code    CHAR(5)       NOT NULL,
  capacity    INT           NOT NULL,
  PRIMARY KEY (venue_num),
  UNIQUE (venue_name),
  FOREIGN KEY (zip_code) REFERENCES zip_area (zip_code)
    ON DELETE RESTRICT,
  CHECK (capacity > 0)
);

CREATE TABLE matches (
  match_num      INT            NOT NULL,
  match_date     DATE           NOT NULL,
  kickoff_time   TIME           NOT NULL,
  status         VARCHAR (20)   NOT NULL DEFAULT 'scheduled',
  home_team_num  INT            NOT NULL,
  away_team_num  INT            NOT NULL,
  venue_num      INT            NOT NULL,
  PRIMARY KEY (match_num),
  UNIQUE (home_team_num, away_team_num),
  UNIQUE (venue_num, match_date, kickoff_time),
  FOREIGN KEY (home_team_num) REFERENCES team (team_num)
    ON DELETE RESTRICT,
  FOREIGN KEY (away_team_num) REFERENCES team (team_num)
    ON DELETE RESTRICT,
  FOREIGN KEY (venue_num) REFERENCES venue (venue_num)
    ON DELETE RESTRICT,
  CHECK (home_team_num <> away_team_num),
  CHECK (status = 'scheduled' OR status = 'played' OR status = 'postponed')
);

CREATE TABLE referee (
  referee_num  INT          NOT NULL,
  first_name   VARCHAR(40)  NOT NULL,
  last_name    VARCHAR(40)  NOT NULL,
  phone        VARCHAR(20)  NOT NULL,
  cert_level   INT          NOT NULL,
  PRIMARY KEY (referee_num),
  CHECK (cert_level BETWEEN 1 AND 3)
);

CREATE TABLE match_referee (
  match_num    INT          NOT NULL,
  referee_num  INT          NOT NULL,
  role         VARCHAR(20)  NOT NULL,
  PRIMARY KEY (match_num, referee_num),
  FOREIGN KEY (match_num) REFERENCES matches (match_num)
    ON DELETE CASCADE,
  FOREIGN KEY (referee_num) REFERENCES referee (referee_num)
    ON DELETE RESTRICT,
  CHECK (role = 'center' OR role = 'assistant')
);

CREATE TABLE plays (
  player_num      INT               NOT NULL,
  match_num       INT               NOT NULL,
  is_starter      BOOLEAN           NOT NULL,
  minutes_played  INT               NOT NULL,
  PRIMARY KEY (player_num, match_num),
  FOREIGN KEY (player_num) REFERENCES player (player_num)
    ON DELETE CASCADE,
  FOREIGN KEY (match_num) REFERENCES matches (match_num)
    ON DELETE CASCADE,
  CHECK (is_starter = TRUE OR is_starter = FALSE),
  CHECK (minutes_played BETWEEN 1 AND 120)
);

CREATE TABLE goal (
  goal_num     INT               NOT NULL,
  match_num    INT               NOT NULL,
  scorer_num   INT               NOT NULL,
  assist_num   INT               NULL,
  minute       INT               NOT NULL,
  is_own_goal  BOOLEAN           NOT NULL DEFAULT FALSE,
  PRIMARY KEY (goal_num),
  FOREIGN KEY (match_num) REFERENCES matches (match_num)
    ON DELETE CASCADE,
  FOREIGN KEY (scorer_num) REFERENCES player (player_num)
    ON DELETE RESTRICT,
  FOREIGN KEY (assist_num) REFERENCES player (player_num)
    ON DELETE SET NULL,
  CHECK (minute BETWEEN 1 AND 120),
  CHECK (is_own_goal = TRUE OR is_own_goal = FALSE)
);

DELIMITER //

CREATE TRIGGER check_player_positions
BEFORE INSERT ON player_position
FOR EACH ROW
BEGIN
  IF (SELECT COUNT(*) FROM player_position
      WHERE player_num = NEW.player_num) >= 3 THEN
      SIGNAL SQLSTATE '45000'
      SET MESSAGE_TEXT = 'A player cannot be assigned to more than three positions';
  END IF;
END //

CREATE TRIGGER check_player_team
BEFORE INSERT ON plays
FOR EACH ROW
BEGIN
  IF (SELECT COUNT(*) FROM player
      JOIN matches ON matches.match_num = NEW.match_num
      WHERE player.player_num = NEW.player_num
      AND player.team_num IN (matches.home_team_num, matches.away_team_num)) = 0 THEN
      SIGNAL SQLSTATE '45000'
      SET MESSAGE_TEXT = 'A player has to be a part of either the home team or the away team of the match';
  END IF;
END //

CREATE TRIGGER check_match_referees
BEFORE INSERT ON match_referee
FOR EACH ROW
BEGIN
  IF NEW.role = 'center' AND
    (SELECT COUNT(*) FROM match_referee
     WHERE match_num = NEW.match_num
     AND role = 'center') >= 1 THEN

     SIGNAL SQLSTATE '45000'
     SET MESSAGE_TEXT = 'A match cannot have more than one center referee';
  END IF;

  IF NEW.role = 'assistant' AND
    (SELECT COUNT(*) FROM match_referee
     WHERE match_num = NEW.match_num
     AND role = 'assistant') >= 2 THEN
     SIGNAL SQLSTATE '45000'
     SET MESSAGE_TEXT = 'A match cannot have more than two assistant referees';
  END IF;
END // 

CREATE TRIGGER check_goal_scorer_team
BEFORE INSERT ON goal
FOR EACH ROW
BEGIN
  IF (SELECT COUNT(*) FROM player
      JOIN matches ON matches.match_num = NEW.match_num
      WHERE player.player_num = NEW.scorer_num
      AND player.team_num IN (matches.home_team_num, matches.away_team_num)) = 0 THEN
      SIGNAL SQLSTATE '45000'
      SET MESSAGE_TEXT = 'A goal scorer has to be a part of either the home team or the away team of the match';
  END IF;
END //

CREATE TRIGGER check_goal_assist
BEFORE INSERT ON goal
FOR EACH ROW
BEGIN
  IF NEW.assist_num IS NOT NULL THEN

    IF NEW.assist_num = NEW.scorer_num THEN
      SIGNAL SQLSTATE '45000'
      SET MESSAGE_TEXT = 'A goal scorer cannot also be the assisting player';
    END IF;

    IF (SELECT COUNT(*) FROM player AS scoring_player
        JOIN player AS assisting_player ON scoring_player.team_num = assisting_player.team_num
        WHERE scoring_player.player_num = NEW.scorer_num
        AND assisting_player.player_num = NEW.assist_num) = 0 THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'An assisting player has to be part of the same team as the goal scorer';
    END IF;
  END IF;
END //  

DELIMITER ;

