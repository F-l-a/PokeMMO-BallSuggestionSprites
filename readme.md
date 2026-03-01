# PokeMMO Ball Suggestion Sprites

This project automatically generates a PokeMMO mod that adds suggestions for the best Poké Balls to use directly onto the Pokémon's battle sprite.

## How it Works

The script follows these steps to generate the mod:

1.  **Extract Sprites**: The script starts by extracting the Pokémon sprites from the `input/battle-sprites.zip` file.

2.  **Load Data**: It loads Pokémon data from `res/monsters_cleaned.json` and Poké Ball data from `res/balls.json`.

3.  **Calculate Best Balls**: For each Pokémon, the script calculates the best Poké Balls to use in different scenarios:
    *   **Full HP**: For the first turn, it considers using a Quick Ball and the next best ball.
    *   **1 HP**: It determines the best balls to use when the Pokémon is at 1 HP.
    *   **1 HP + Sleep**: It calculates the best balls to use when the Pokémon is at 1 HP and asleep.

4.  **Manipulate Sprites**: The script then edits the front sprite of each Pokémon to add:
    *   Icons of the recommended Poké Balls.
    *   The catch chance percentage on top of the ball icon (if it's less than 100%).
    *   A "SLP" text if putting the Pokémon to sleep is recommended.
    *   A recoil icon if the Pokémon has recoil moves at level 30.

5.  **Package Mod**: Finally, it packages the modified sprites, along with an `info.xml` file and an icon, into a `.zip` file located in the `output` directory. This file is ready to be used as a mod in PokeMMO.

## Configuration

You can customize the script's behavior by editing the `config.ini` file:

*   **`[CatchCalculator]`**:
    *   `use_level_ball`: Set to `true` or `false` to include or exclude the Level Ball in calculations.
    *   `catch_chance_threshold`: The minimum catch chance percentage for a ball to be considered.
    *   `use_expected_cost`: Set to `true` to use a cost-based calculation for determining the best ball.
    *   `turn_cost_default`, `turn_cost_recoil`, `turn_cost_asleep`: Costs associated with different in-battle actions, used when `use_expected_cost` is `true`.
*   **`[SpriteManipulator]`**:
    *   `text_color`: The color of the catch chance text.
    *   `outline_color`: The color of the outline around the text.
*   **`[ModPackager]`**:
    *   `author`, `description`, `name`, `version`: Information that will be written to the mod's `info.xml` file.
*   **`[Logging]`**:
    *   `enable_debug_log`: Set to `true` to enable detailed logging in `debug.log`.

## How to Use

1.  Place your `battle-sprites.zip` file inside the `input` directory.
2.  (Optional) Place a `icon.png` file in the `input` directory to be used as the mod's icon.
3.  Run the `main.py` script:
    ```bash
    python src/main.py
    ```
4.  The generated mod will be created in the `output` directory.

## File Structure

```
├── config.ini
├── readme.md
├── input/
│   └── battle-sprites.zip
├── output/
├── res/
│   ├── balls.json
│   ├── monsters_cleaned.json
│   └── sprites/
│       └── balls/
└── src/
    ├── catch_calculator.py
    ├── file_extractor.py
    ├── logger_config.py
    ├── main.py
    ├── mod_packager.py
    └── sprite_manipulator.py
```

*   **`input/`**: Directory for the input files.
*   **`output/`**: Directory where the generated mod will be saved.
*   **`res/`**: Contains resource files like data and ball sprites.
*   **`src/`**: Contains the Python source code.

## Disclaimer

The Pokémon and Poké Ball images are the property of Nintendo/The Pokémon Company. This project is a non-commercial mod for the game PokeMMO and the assets are used under fair use for that purpose.

## Credits

*   The `mod_packager.py` script is based on the logic from UncleTyrone's [Bullseye-Injector](https://github.com/UncleTyrone/Bullseye-Injector/blob/main/mod_packager.py).
*   The `monsters_cleaned.json` file is generated using [PokeMMO-dex-manip](https://github.com/F-l-a/PokeMMO-dex-manip).
