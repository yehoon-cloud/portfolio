# Networked 3-Card Poker

A client-server version of 3-card poker in Java and JavaFX. The server deals hands, settles the Ante, Play, and Pair Plus bets, and tracks each player's balance. A server board window shows up to eight connected players at once.

## Features

- Up to eight clients connect over TCP sockets, each starting with a $1,000 budget.
- Deal, Play, Fold, and Fresh Start actions, with bet limits checked on the client.
- Server board with a connection log and a live table of each player's rounds and winnings.
- Light and dark themes on the client.

## Structure

| Path | Contents |
|---|---|
| `server/` | Game logic, TCP server, and the server board window |
| `client/` | Player window |

`Card`, `Deck`, `PokerInfo`, and `ThreeCardLogic` are the same in both modules, so each module builds on its own.

## Run

Requires Java 11 or newer and Maven.

Start the server first:

```bash
cd server
mvn compile exec:java
```

In the server window, click **Start** (port 5555), then **Go to Board**.

Then start a client in another terminal. Run this once per player:

```bash
cd client
mvn compile exec:java
```

Enter port `5555` and IP `127.0.0.1`.

## Test

```bash
cd server
mvn test
```

The tests cover hand ranking, dealer qualification, Pair Plus payouts, and game settlement.
