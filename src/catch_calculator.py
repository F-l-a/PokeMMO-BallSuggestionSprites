import json
import configparser
import logging
from unidecode import unidecode

config = configparser.ConfigParser(interpolation=None)
config.read('config.ini')

USE_LEVEL_BALL = config.getboolean('CatchCalculator', 'use_level_ball')
CATCH_CHANCE_THRESHOLD = config.getint('CatchCalculator', 'catch_chance_threshold')
USE_EXPECTED_COST = config.getboolean('CatchCalculator', 'use_expected_cost')
TURN_COST_DEFAULT = config.getint('CatchCalculator', 'turn_cost_default')
TURN_COST_RECOIL = config.getint('CatchCalculator', 'turn_cost_recoil')
TURN_COST_ASLEEP = config.getint('CatchCalculator', 'turn_cost_asleep')


def catch_chance(hp_percent, pokemon_rate, ball_rate, status_rate):
    """Calculates the catch chance percentage."""
    total_hp = 100
    
    x = (3 * total_hp - 2 * hp_percent) * (pokemon_rate * ball_rate) / (3 * total_hp) * status_rate
    x = max(1, x)
    
    y = 1048560 / ((16711680 / x)**0.25)
    
    chance = y / 65536
    percent = pow(chance, 4)
    percent = min(percent, 1)
    
    return round(percent * 100, 2)

def is_ball_usable(ball_name, pokemon_data):
    """Checks if a specific ball can be used on a given Pokemon."""
    pokemon_types = pokemon_data.get('types', [])
    # Assuming 'evolutions' is a list of strings describing evolution methods
    pokemon_evolutions = pokemon_data.get('evolutions', [])
    pokemon_weight = pokemon_data.get('weight', 0)
    pokemon_speed = pokemon_data.get('speed', 0)

    if ball_name == 'Net Ball':
        return 'WATER' in pokemon_types or 'BUG' in pokemon_types
    if ball_name == 'Moon Ball':
        # This is a simplification. A real implementation would need to check evolution details.
        return any('Moon Stone' in str(evo) for evo in pokemon_evolutions)
    if ball_name == 'Heavy Ball':
        return pokemon_weight >= 2000 # Weight is in tenths of a kg, so 200kg
    if ball_name == 'Friend Ball' or ball_name == 'Luxury Ball':
            return any('happiness' in str(evo) for evo in pokemon_evolutions)
    if ball_name == 'Fast Ball':
        return pokemon_speed >= 100
    
    # For all other balls, it's always usable
    return True

def get_best_balls(pokemon_data, balls_data):
    """Determines the best balls to display based on catch chance and usability rules."""
    pokemon_name = unidecode(pokemon_data.get('name', 'Unknown')) # Normalize the name
    logging.debug(f"--- Analyzing balls for {pokemon_name} ---")
    
    full_hp_no_status_balls = []
    one_hp_no_status_balls = []
    one_hp_status_balls = []

    pokemon_rate = pokemon_data.get('catch_rate', 0)

    for ball in balls_data:
        ball_name = ball['name']
        
        # Dusk Ball is not considered for suggestions since it's only better in specific locations / nighttime
        if ball_name == 'Dusk Ball' or (ball_name == 'Level Ball' and not USE_LEVEL_BALL):
            continue
            
        ball_rate = ball['catchMultiplier']
        
        if not is_ball_usable(ball_name, pokemon_data):
            continue

        # Full HP, no status
        chance_full_hp = catch_chance(100, pokemon_rate, ball_rate, 1)
        full_hp_no_status_balls.append({'ball': ball_name, 'chance': chance_full_hp, 'price': ball.get('price', 999999)})

        if ball_name == 'Quick Ball':
            continue

        # 1 HP, no status
        chance_one_hp = catch_chance(1, pokemon_rate, ball_rate, 1)
        one_hp_no_status_balls.append({'ball': ball_name, 'chance': chance_one_hp, 'price': ball.get('price', 999999)})

        # 1 HP, status
        chance_one_hp_status = catch_chance(1, pokemon_rate, ball_rate, 2)
        one_hp_status_balls.append({'ball': ball_name, 'chance': chance_one_hp_status, 'price': ball.get('price', 999999), 'status': 2})

    # Quick Ball is a special case for the first turn and should not be part of the main calculation.
    # We extract it here and then remove it from the list used for other calculations.
    quick_ball_info = next((b for b in full_hp_no_status_balls if b['ball'] == 'Quick Ball'), None)
    full_hp_no_status_balls = [b for b in full_hp_no_status_balls if b['ball'] != 'Quick Ball']

    if USE_EXPECTED_COST:
        logging.debug("--- Using Expected Cost strategy ---")

        # Helper to find the best ball based on minimum expected cost
        def get_best_by_expected_cost(ball_list, context, turn_cost):
            best_ball = None
            min_expected_cost = float('inf')
            for ball in ball_list:
                if ball['chance'] > 0:
                    # A simpler, more intuitive model is to just add the turn cost to the ball price.
                    # Expected cost = (price + turn_cost) / probability
                    p = ball['chance'] / 100.0
                    expected_cost = (ball['price'] + turn_cost) / p
                    logging.debug(f"[{context}] Ball: {ball['ball']}, Chance: {ball['chance']}%, Price: {ball['price']}, Turn Cost: {turn_cost}, Expected Cost: {expected_cost:.2f}")
                    if expected_cost < min_expected_cost:
                        min_expected_cost = expected_cost
                        best_ball = ball
            logging.debug(f"[{context}] Best ball by Expected Cost: {best_ball}")
            return best_ball

        # Determine turn costs based on additive logic
        recoil_cost = TURN_COST_RECOIL if pokemon_data.get('has_recoil_at_level_30') else 0
        
        full_hp_turn_cost = TURN_COST_DEFAULT # full HP scenario doesn't have recoil because we throw the ball before it hits itself
        one_hp_turn_cost = TURN_COST_DEFAULT + recoil_cost
        one_hp_status_turn_cost = TURN_COST_DEFAULT + TURN_COST_ASLEEP + recoil_cost

        best_ball_full_hp = get_best_by_expected_cost(full_hp_no_status_balls, "Full HP", full_hp_turn_cost)
        best_ball_one_hp = get_best_by_expected_cost(one_hp_no_status_balls, "1HP No Status", one_hp_turn_cost)
        best_ball_one_hp_status = get_best_by_expected_cost(one_hp_status_balls, "1HP Status", one_hp_status_turn_cost)
        
        return {
            "full_hp": {
                "quick_ball": quick_ball_info,
                "best_ball": best_ball_full_hp,
                "second_best_ball": None # Not calculated in this strategy
            },
            "one_hp": {
                "no_status": best_ball_one_hp,
                "status": best_ball_one_hp_status
            }
        }

    # Find best balls for full HP (CATCH_CHANCE_THRESHOLD% chance, lowest price)
    best_ball_full_hp = None
    second_best_ball_full_hp = None
    candidates = [b for b in full_hp_no_status_balls if b['chance'] >= CATCH_CHANCE_THRESHOLD]
    if candidates:
        # Sort by price (asc) and then by chance (desc) as a tie-breaker
        sorted_candidates = sorted(candidates, key=lambda x: (x['price'], -x['chance']))
        best_ball_full_hp = sorted_candidates[0]
        if len(sorted_candidates) > 1:
            second_best_ball_full_hp = sorted_candidates[1]

    # Find best ball for 1 HP, no status
    best_ball_one_hp = None
    if one_hp_no_status_balls:
        logging.debug(f"[1HP No Status] Analyzing {len(one_hp_no_status_balls)} possible balls.")
        candidates = [b for b in one_hp_no_status_balls if b['chance'] >= CATCH_CHANCE_THRESHOLD]
        logging.debug(f"[1HP No Status] Found {len(candidates)} candidates above threshold ({CATCH_CHANCE_THRESHOLD}%).")
        if candidates:
            # Primary: cheapest ball above threshold
            sorted_candidates = sorted(candidates, key=lambda x: (x['price'], -x['chance']))
            best_ball_one_hp = sorted_candidates[0]
            logging.debug(f"[1HP No Status] Primary choice (cheapest above threshold): {best_ball_one_hp}")
        else:
            # Fallback: highest catch chance overall
            logging.debug("[1HP No Status] No candidates above threshold. Using fallback (highest chance).")
            sorted_balls = sorted(one_hp_no_status_balls, key=lambda x: (-x['chance'], x['price']))
            best_ball_one_hp = sorted_balls[0]
            logging.debug(f"[1HP No Status] Fallback choice: {best_ball_one_hp}")

    # Find best ball for 1 HP, status
    best_ball_one_hp_status = None
    if one_hp_status_balls:
        logging.debug(f"[1HP Status] Analyzing {len(one_hp_status_balls)} possible balls.")
        candidates = [b for b in one_hp_status_balls if b['chance'] >= CATCH_CHANCE_THRESHOLD]
        logging.debug(f"[1HP Status] Found {len(candidates)} candidates above threshold ({CATCH_CHANCE_THRESHOLD}%).")
        if candidates:
            # Primary: cheapest ball above threshold
            sorted_candidates = sorted(candidates, key=lambda x: (x['price'], -x['chance']))
            best_ball_one_hp_status = sorted_candidates[0]
            logging.debug(f"[1HP Status] Primary choice (cheapest above threshold): {best_ball_one_hp_status}")
        else:
            # Fallback: highest catch chance overall
            logging.debug("[1HP Status] No candidates above threshold. Using fallback (highest chance).")
            sorted_balls = sorted(one_hp_status_balls, key=lambda x: (-x['chance'], x['price']))
            best_ball_one_hp_status = sorted_balls[0]
            logging.debug(f"[1HP Status] Fallback choice: {best_ball_one_hp_status}")
        
    return {
        "full_hp": {
            "quick_ball": quick_ball_info,
            "best_ball": best_ball_full_hp,
            "second_best_ball": second_best_ball_full_hp
        },
        "one_hp": {
            "no_status": best_ball_one_hp,
            "status": best_ball_one_hp_status
        }
    }
