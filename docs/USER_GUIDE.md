# Online Texas Hold'em — User Guide

**Team 5 Capstone Project | University of West Florida**

---

## Overview

**Online Texas Hold'em** is a multiplayer poker application built for players of all skill levels, with a focus on beginners. It lets you play real Texas Hold'em against other players online, manage a friends list, and chat — all through a clean desktop interface. If you have never played poker before, the built-in Tutorial will walk you through everything before you sit at a real table.

---

## Table of Contents

1. [Creating an Account](#1-creating-an-account)
2. [Logging In](#2-logging-in)
3. [The Home Screen](#3-the-home-screen)
4. [Playing a Game (Random Matchmaking)](#4-playing-a-game-random-matchmaking)
5. [The Poker Table](#5-the-poker-table)
6. [The Tutorial](#6-the-tutorial)
7. [Friends](#7-friends)
8. [Direct Messaging a Friend](#8-direct-messaging-a-friend)
9. [Logging Out](#9-logging-out)
10. [Common Questions](#10-common-questions)

---

## 1. Creating an Account

When you open the application for the first time you will see the **Login** screen. If you do not yet have an account, click the **Sign Up** link at the bottom of the login form.

![Sign Up link on the Login screen](../screenshots/user/log_in.png)

On the Sign Up screen, fill in:

| Field | Notes |
|---|---|
| Username | Pick something unique — this is what other players will see |
| Password | Choose a secure password you will remember |

Click **Sign Up** to create your account. You will be taken to the Home screen automatically.

![Sign Up form filled in](../screenshots/user/sign_up.png)

---

## 2. Logging In

Enter your **Username** and **Password**, then click **LOG IN**.

![Login screen with fields highlighted](../screenshots/user/log_in.png)

If either field is wrong you will see a red error message below the form. Double-check your username and password and try again. If you cannot connect to the server, make sure the application host has the server running (see the Technical Guide).

---

## 3. The Home Screen

After logging in you land on the **Home Screen**. It greets you by name and gives you access to everything in the app.

![Home Screen showing all buttons](../screenshots/user/main_menu.png)

| Button | What it does |
|---|---|
| **PLAY NOW** | Joins the matchmaking queue and finds you a 3-player game |
| **TUTORIAL** | Opens the interactive tutorial — recommended for new players |
| **?** (top-left) | Opens the About panel with app information |
| **Friends** (top-right) | Opens your Friends list |
| **➜]** (top-right) | Logs you out |

---

## 4. Playing a Game (Random Matchmaking)

Click **PLAY NOW** from the Home Screen.

![Waiting Room / Matchmaking screen](../screenshots/user/matchmaking.png)

The app will connect to the server and place you in a queue. You will see:

- Your position in the queue
- How many players have joined out of the 3 needed
- A live status message updating in real time

Once three players are in the queue the game starts automatically and you are moved to the Poker Table.

Click **CANCEL** at any time to leave the queue and return to the Home Screen.

---

## 5. The Poker Table

This is where the actual game is played.

![Full Poker Table screen](../screenshots/user/game_menu.png)

### Layout

| Area | Description |
|---|---|
| **Top / sides** | Opponent seats — you can see their chip counts but not their cards |
| **Center** | The community cards (shared by all players) and the pot amount |
| **Bottom** | Your two hole cards, your chip count, and the action buttons |
| **Right sidebar** | Game Feed (action log) and in-game Chat |

### Your Turn

When it is your turn a gold countdown timer appears:

> **"Your turn! (20s)"**

The action buttons light up. You must act before the timer hits zero or you are automatically folded.

### Action Buttons

| Button | What it does |
|---|---|
| **FOLD** | Give up your hand. You lose chips already bet but risk nothing more. |
| **CALL** | Match the current bet to stay in the hand. |
| **RAISE** | Open a dialog to enter a raise amount (must be between the minimum raise and your total chips). |
| **LEAVE** | Leave the table and return to the Home Screen. |

![Raise dialog box](../screenshots/user/raise_menu.png)

### Betting Roles

Each player is assigned a role at the start of each hand, shown next to their name:

| Tag | Role |
|---|---|
| **[D]** | Dealer |
| **[SB]** | Small Blind — posts 1 chip automatically |
| **[BB]** | Big Blind — posts 2 chips automatically |

### Betting Rounds

A hand of Texas Hold'em consists of four betting rounds:

1. **Pre-Flop** — You have your two hole cards. Everyone bets.
2. **Flop** — Three community cards are revealed. Another round of betting.
3. **Turn** — A fourth community card is revealed. Another round of betting.
4. **River** — The fifth and final community card is revealed. Final round of betting.

After the River, if more than one player remains, cards are shown (the **Showdown**) and the best hand wins the pot.

### After a Hand Ends

A **NEW HAND** button appears at the bottom of the screen. Click it when you are ready to deal the next hand.

![End of hand with NEW HAND button](../screenshots/user/game_end.png)

### Game Feed and Chat

The right sidebar has two sections:

- **GAME FEED** — Automatically logs every action (bets, folds, winners) so you never miss what happened.
- **CHAT** — Type a message and click **SEND** (or press Enter) to chat with everyone at the table.

![Sidebar showing game feed and chat](../screenshots/user/game_feed_and_chat.png)

---

## 6. The Tutorial

Click **TUTORIAL** from the Home Screen to open the interactive tutorial. It is designed for complete beginners but is a useful refresher for anyone.

![Tutorial opening screen, Step 1](../screenshots/user/tutorial_1.png)

The tutorial walks you through these topics in order:

| Step | Topic |
|---|---|
| 1 | What is Poker? |
| 2 | The Cards — suits and ranks |
| 3 | Hand Rankings (Royal Flush down to High Card) |
| 4 | Table Layout — what each part of the screen means |
| 5 | Blinds — Dealer, Small Blind, Big Blind |
| 6 | Player Actions — Fold, Check, Call, Raise, All In |
| 7 | Betting Rounds — Pre-Flop, Flop, Turn, River |
| 8–end | Practice Hands — simulated scenarios to test your knowledge |

Use the **BACK** and **NEXT** buttons to move between steps. The prompt bar at the bottom of each step gives you a plain-English explanation of what you are looking at.

![Hand Rankings step](../screenshots/user/hand_ranking.png)

![Practice hand showing simulated table state](../screenshots/user/tutorial_example.png)

When you reach the final step the NEXT button changes to **FINISH**, which returns you to the Home Screen.

---

## 7. Friends

Click the **Friends** button on the Home Screen to open the Friends screen.

![Friends screen, Your Friends tab](../screenshots/user/your_friends.png)

The Friends screen has two tabs:

### Your Friends Tab

Shows everyone who has accepted your friend request (or whose request you accepted). Each entry shows:

- Their username
- Their current status: **Online** (green), **In Game** (blue), or **Offline** (grey)
- A **Chat** button to open a direct message window
- A **Remove** button to unfriend them

Incoming friend requests appear at the top of this tab with **Accept** and **Decline** buttons.

### Search for Friends Tab

Click the **Search for Friends** tab to find other players.

![Search for Friends tab with a search result](../screenshots/user/search_friends.png)

Type a username in the search box and click **Search** (or press Enter). Any matching players appear as results. Click **Add Friend** next to a player to send them a friend request. The button changes to **Sent!** to confirm. If you are already friends with a player they will show "Already friends" instead of the button.

---

## 8. Direct Messaging a Friend

From the Friends screen, click the **Chat** button next to any friend to open a private chat window.

![Private chat window open with a conversation](../screenshots/user/friends_chat.png)

- Previous messages between you and that friend are loaded automatically.
- Type in the message box at the bottom and click **Send** (or press Enter).
- The window can stay open while you use the rest of the app.
- When you close the chat window the conversation is saved — you will see it the next time you open chat with that friend.

---

## 9. Logging Out

Click the **➜]** button in the top-right corner of the Home Screen. A confirmation dialog will appear asking if you are sure. Click **OK** to log out. You will be returned to the Login screen.

![Logout confirmation dialog](../screenshots/user/log_out.png)

---

## 10. Common Questions

**The game is not connecting — what do I do?**
The backend server must be running before you can log in or play. Contact whoever is hosting the server and ask them to start it. You will see a "Could not connect to server" message on the login screen if it is offline.

**I ran out of chips. What happens?**
If you go all-in and lose, you are out of chips for that game session. Leave the table and join a new random game — you start every fresh game with 1,000 chips.

**A player did not take their turn and disappeared.**
Each player has a 20-second countdown to act. If the timer reaches zero, the server automatically folds their hand. Play continues normally with the remaining players.

**I sent a friend request — how does the other player receive it?**
Friend requests are delivered in real time through the application. The other player will see the request appear at the top of their Friends screen the moment it arrives, as long as they are logged in. If they are offline, the request will be waiting for them when they next open the Friends screen.

**Can I play on multiple devices at the same time?**
No. Each account supports one active session. Logging in on a second device will cause connection issues.
