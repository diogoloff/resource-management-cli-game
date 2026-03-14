# Resource Management CLI Game

## Video Demo

[VIDEO_URL](https://youtu.be/ZTgHcBDhQVw)

## Description

Resource Management CLI Game is a command-line strategy game written in Python where the player manages resources, upgrades buildings, and optimizes production over time. The objective of the game is to grow a small settlement into an efficient production system by upgrading buildings and managing resource storage limits.

The game simulates a simple incremental economy system where resources are produced automatically based on the player's buildings. Players must decide when to upgrade buildings in order to increase production while also managing warehouse capacity.

The project was developed as the final project for the CS50’s Introduction to Programming with Python course and demonstrates concepts such as state management, file persistence, modular design, and automated testing with pytest.

## How the Game Works

When the program starts, the player can create a new game or load a previously saved game. The game stores its state in a save file so progress can persist between executions.

Each building in the game produces a specific resource per hour. Over time, the resources accumulate automatically based on the elapsed time since the last update.

However, production is limited by the warehouse capacity. If a resource reaches the warehouse limit, production stops until the player increases the storage capacity or spends the resource.

The player interacts with the game through a command-line menu that allows them to:

* View the current status of resources and buildings
* Upgrade buildings
* Save the game
* Exit the game

The game calculates resource production dynamically using the time elapsed since the last recorded update. This allows the simulation to continue progressing even when the program is not running.

## Project Structure

The project contains the following main files:

project.py
This is the main application file. It contains the game logic, menu system, resource calculations, building upgrades, and save/load mechanisms.

test_project.py
This file contains automated unit tests written using pytest. The tests validate important functions of the project such as time calculations, production logic, warehouse limits, and game initialization.

requirements.txt
This file indicates that the project has no external dependencies. The game uses only Python’s standard library.

## Design Decisions

One of the main goals of this project was to keep the architecture simple while still demonstrating clear separation of responsibilities.

The game state is stored in a dictionary that contains information such as:

* player name
* current resources
* building levels
* last update timestamp

Using a dictionary made it easier to serialize and save the state to a file.

Another important design decision was calculating production using elapsed time instead of running continuous loops. This approach allows the game to simulate idle progress and avoids unnecessary CPU usage.

The save system was implemented using simple file storage so that the game can persist player progress between sessions. When the game loads, it calculates the time difference from the last update and generates the resources that would have been produced during that time.

## Testing

Unit tests were implemented using pytest. The tests focus on validating core functions such as:

* resource production calculations
* warehouse limit logic
* time-based resource generation
* game initialization

Testing these functions ensures that the core mechanics of the game behave correctly and remain stable when the code evolves.

## Future Improvements

Possible improvements for the project include:

* adding more building types
* introducing additional resources
* implementing a more complex upgrade system
* adding random events or challenges
* improving the command-line interface

These features could make the game deeper and more engaging while maintaining its simplicity as a CLI application.

## Conclusion

This project demonstrates how Python can be used to create a small but complete application with persistent state, modular logic, and automated tests.

While the game is intentionally simple, it showcases important programming concepts such as time-based simulation, data persistence, and unit testing in a clean and maintainable way.
