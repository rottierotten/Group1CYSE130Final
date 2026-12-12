# CYSE 130 Final Project - Group 1
# BLACKOUT: Prisoner 409


import datetime

AUDIT_LOG_FILE = "audit_log.txt"
SAVE_FILE = "blackout_save.txt"

# Room and item names used to check saved games.
ROOMS = ["cell_block", "laundry_room", "guard_hallway", "terminal",
         "records_room", "courtyard", "crossing", "exit_gate"]
ITEMS = ["Transfer Notice", "Original Record", "Staff Keycard",
         "Modified Record", "Payment Ledger", "Gate Pass"]

minutes = 47
alert = 0
trust = 0
inventory = []
current_room = "cell_block"


# Game state

def reset_game():
    global minutes, alert, trust, inventory, current_room
    minutes = 47
    alert = 0
    trust = 0
    inventory = []
    current_room = "cell_block"


def log_event(message):
    # Record the actual date and time.
    try:
        with open(AUDIT_LOG_FILE, "a") as file:
            file.write(f"[{datetime.datetime.now()}] {message}\n")
    except OSError:
        print("Warning: The audit log could not be written.")


def add_item(item):
    if item not in inventory:
        inventory.append(item)
        print(f"[Collected: {item}]")
        log_event(f"Item collected: {item}")


def remove_item(item):
    if item in inventory:
        inventory.remove(item)
        log_event(f"Item removed: {item}")


def show_inventory():
    print("\n--- INVENTORY ---")
    if len(inventory) == 0:
        print("You have no items yet.")
    for item in inventory:
        print("-", item)
        if item == "Transfer Notice":
            print("  A secret transfer scheduled for 3:00 AM.")
        elif item == "Original Record":
            print("  Your real sentence: 12 months. Four weeks remaining.")
        elif item == "Staff Keycard":
            print("  Nora's access card for the records room.")
        elif item == "Modified Record":
            print("  Your wristband number is now linked to Richard Hale's name.")
        elif item == "Payment Ledger":
            print("  A payment record connecting Hale to the warden.")
        elif item == "Gate Pass":
            print("  Victor's promised route out. Is it genuine?")


def evidence_count():
    count = 0
    if "Original Record" in inventory:
        count += 1
    if "Modified Record" in inventory:
        count += 1
    if "Payment Ledger" in inventory:
        count += 1
    return count


def show_status():
    print(f"\nTime left: {minutes} min | Alert: {alert}/5 | Trust: {trust}/3 | Evidence: {evidence_count()}/3")


def spend_time(cost):
    global minutes
    minutes -= cost
    if minutes < 0:
        minutes = 0
    print(f"[Time used: {cost} minutes]")


def raise_alert():
    global alert
    alert += 1
    print(f"[Security alert increased: {alert}/5]")
    log_event("Security alert increased.")


def get_choice(max_choice, in_game):
    # Invalid input does not affect the player’s stats.
    while True:
        if in_game:
            print("Commands: inv | status | save | menu")
        try:
            answer = input("Your choice: ").strip().lower()
            print()
        except (EOFError, KeyboardInterrupt):
            print("\nInput closed. Returning safely.")
            if in_game:
                return 0
            return 5
        if in_game and answer == "inv":
            show_inventory()
        elif in_game and answer == "status":
            show_status()
        elif in_game and answer == "save":
            save_game()
        elif in_game and answer == "menu":
            print("Returning to menu. Unsaved progress will not be kept.")
            return 0
        else:
            try:
                choice = int(answer)
                if 1 <= choice <= max_choice:
                    return choice
                print(f"Please enter a number from 1 to {max_choice}.")
                log_event("Invalid menu choice: outside allowed range.")
            except ValueError:
                print("Please enter a valid number or one of the listed commands.")
                log_event("Invalid menu choice: not a number.")


# Save and load
# Basic check for changes to the save file. This is not cryptographic protection.

def check_value(room, saved_minutes, saved_alert, saved_trust, saved_items):
    value = saved_minutes * 3 + saved_alert * 7 + saved_trust * 11
    number = 1
    for name in ROOMS:
        if name == room:
            value += number * 17
        number += 1
    number = 1
    for name in ITEMS:
        if name in saved_items:
            value += number * 23
        number += 1
    return value


def save_game():
    try:
        with open(SAVE_FILE, "w") as file:
            file.write("BLACKOUT1\n")
            file.write(current_room + "\n")
            file.write(str(minutes) + "\n")
            file.write(str(alert) + "\n")
            file.write(str(trust) + "\n")
            file.write(str(check_value(current_room, minutes, alert, trust, inventory)) + "\n")
            for item in inventory:
                file.write(item + "\n")
        print("Game saved. You can load this progress from the main menu.")
        log_event(f"Saved game in {current_room}.")
    except OSError:
        print("The game could not be saved.")
        log_event("Save failed.")


def reject_save():
    print("Save rejected: the data is invalid or may have been changed.")
    log_event("Save tamper check failed.")
    return False


def load_game():
    global current_room, minutes, alert, trust, inventory
    try:
        with open(SAVE_FILE, "r") as file:
            lines = file.readlines()
        if len(lines) < 6 or len(lines) > 6 + len(ITEMS):
            return reject_save()
        if lines[0].strip() != "BLACKOUT1":
            return reject_save()
        saved_room = lines[1].strip()
        saved_minutes = int(lines[2])
        saved_alert = int(lines[3])
        saved_trust = int(lines[4])
        saved_check = int(lines[5])
        if saved_room not in ROOMS:
            return reject_save()
        if not (1 <= saved_minutes <= 47 and 0 <= saved_alert < 5 and 0 <= saved_trust <= 3):
            return reject_save()
        saved_items = []
        for line in lines[6:]:
            item = line.strip()
            if item not in ITEMS or item in saved_items:
                return reject_save()
            saved_items.append(item)
        if saved_check != check_value(saved_room, saved_minutes, saved_alert, saved_trust, saved_items):
            return reject_save()
        # Change game state only after all checks pass.
        current_room = saved_room
        minutes = saved_minutes
        alert = saved_alert
        trust = saved_trust
        inventory = saved_items
        print("Game loaded successfully.")
        log_event(f"Loaded game in {current_room}.")
        return True
    except FileNotFoundError:
        print("No saved game found.")
        return False
    except ValueError:
        return reject_save()
    except OSError:
        print("The save file could not be read.")
        return False


# Story locations

def introduction():
    print("\nBLACKOUT: PRISONER 409")
    print("You are Jamie Carter, eleven months into a one-year prison sentence.")
    print("Four more weeks and you can finally go home.")
    print("It is 2:13 AM. The lights suddenly go out. Then your cell door clicks open.")
    print("Red emergency lights flicker on. You hear footsteps in the hall.")
    print("A voice over the intercom announces that a prisoner transfer bus leaves at 3:00 AM.")
    print("You have 47 minutes to find out what is going on.")
    print("Actions use up time. Reading, checking your inventory and saving do not.")
    print("If the security alert reaches 5, you get caught. Earning trust may get you help.")


def cell_block():
    global trust
    print("\nCHAPTER 1: THE CELL BLOCK")
    print('Elias, your cellmate, grabs your arm. "Look. Your number is on this list."')
    print('"They moved three men last week. Nobody will tell us where they went."')
    print("He holds out a folded notice. Your court papers are still tucked away with your belongings.")
    print("\n1. Ask Elias to explain.")
    print("2. Find your sentencing papers.")
    print("3. Leave before anyone notices the open door.")
    choice = get_choice(3, True)
    if choice == 0:
        return "menu"
    if choice == 1:
        spend_time(4)
        print("The notice lists your wristband number, 409. The destination is blank.")
        print('Elias: "My number is on here too. We need to find out where that bus is going."')
        add_item("Transfer Notice")
        trust += 1
    elif choice == 2:
        spend_time(3)
        print("You find your court papers. One year, just as you remember. You take them with you.")
        add_item("Original Record")
    else:
        spend_time(1)
        print("You leave with unanswered questions.")
    return "laundry_room"


def laundry_room():
    global trust
    print("\nCHAPTER 2: THE LAUNDRY ROOM")
    print('Nora, a laundry worker, stares at your wristband. "409? Wait. You were released three months ago."')
    print('"I never left," you tell her. Nora goes quiet. "Then someone must have changed your record."')
    print("She looks frightened. A staff access card hangs from her belt.")
    print("\n1. Ask Nora how you can check your record.")
    print("2. Help her gather the scattered staff papers.")
    print("3. Continue toward the security hallway.")
    choice = get_choice(3, True)
    if choice == 0:
        return "menu"
    if choice == 1:
        spend_time(4)
        trust += 1
        print('Nora: "There should be an older copy of your record. Ask Reed to let you see it."')
        print('"You might need to enter a check number before the system lets you in."')
    elif choice == 2:
        spend_time(6)
        trust += 2
        print('Nora: "Thanks. Here, take my staff card. Reed will know what it is."')
        add_item("Staff Keycard")
    else:
        spend_time(1)
        print("You hear Nora whisper, 'Be careful,' as you leave.")
    return "guard_hallway"


def guard_hallway():
    print("\nCHAPTER 3: THE SECURITY HALLWAY")
    print('Officer Reed looks at his screen. "409. Richard Hale. Twenty years."')
    print('You shake your head. "Twenty years? I got one! My name is Jamie Carter."')
    print('Reed frowns. "I can let you see the old records, but I need to know you are telling the truth."')
    print("\n1. Ask to use the emergency records screen.")
    print("2. Ask Reed to verify your story.")
    print("3. Ask to continue toward the courtyard.")
    choice = get_choice(3, True)
    if choice == 0:
        return "menu"
    if choice == 1:
        spend_time(2)
        if "Staff Keycard" in inventory:
            print("Reed recognizes Nora's card and lets you into the records room.")
            remove_item("Staff Keycard")
            log_event("Records access approved with staff card.")
            return "records_room"
        print("Reed opens the emergency records screen for you.")
        return "terminal"
    elif choice == 2:
        spend_time(4)
        if "Transfer Notice" in inventory or "Original Record" in inventory or trust >= 2:
            print('Reed: "Something is wrong here. Go check the records. I will keep watch."')
            log_event("Records access approved after verification.")
            return "records_room"
        print('Reed: "I still need proof. Try the emergency records screen."')
        return "terminal"
    else:
        spend_time(2)
        print('Reed: "Head to the courtyard waiting area. I will see what I can find."')
        return "courtyard"


def terminal():
    print("\nCHALLENGE 1: THE EMERGENCY RECORDS SCREEN")
    print("Reed brings up an older copy of your record. You can view it, but you cannot edit it.")
    print("The screen asks for a check number to make sure you have the right record.")
    print("Your wristband reads 409. Add the three digits together.")
    print("Then add 12, the number of months in your original sentence.")
    print("\n1. 21")
    print("2. 24")
    print("3. 25")
    print("4. Cancel and continue to the courtyard.")
    choice = get_choice(4, True)
    if choice == 0:
        return "menu"
    if choice == 3:
        spend_time(3)
        print("Access approved. The records room opens.")
        log_event("Backup check number correct; read-only access approved.")
        return "records_room"
    elif choice == 4:
        spend_time(1)
        return "courtyard"
    else:
        spend_time(4)
        raise_alert()
        print("The screen flashes red. Wrong number. You can try again or cancel.")
        log_event("Backup check number incorrect.")
        return "terminal"


def records_room():
    print("\nCHAPTER 4: THE RECORDS ROOM")
    print("You find an old record: Jamie Carter, prisoner 409, sentence of 12 months.")
    print("The current record reads: Richard Hale, prisoner 409, sentence of 20 years.")
    print("You open a private payment ledger. It lists payments the warden received.")
    print("One entry catches your eye: $250,000 from Richard Hale. He was let out that same night.")
    print("Another entry records a payment to Victor for retrieving missing documents.")
    print("It finally makes sense. Hale paid the warden to let him out early. The warden made it look as though you were Hale.")
    print("On paper, you went home three months ago and Hale is still in prison. In reality, you are serving his sentence.")
    print("A note on the desk says inspectors arrive tomorrow morning. The warden needs you gone before they see who is really in his prison.")
    print("\n1. Collect the documents that prove what happened.")
    print("2. Take only the changed record and hurry out.")
    print("3. Leave everything and save time.")
    choice = get_choice(3, True)
    if choice == 0:
        return "menu"
    if choice == 1:
        if "Original Record" in inventory:
            spend_time(8)
        else:
            spend_time(11)
        add_item("Original Record")
        add_item("Modified Record")
        add_item("Payment Ledger")
        log_event("Three evidence records collected.")
    elif choice == 2:
        spend_time(4)
        add_item("Modified Record")
    else:
        spend_time(1)
    return "courtyard"


def courtyard():
    print("\nCHAPTER 5: THE COURTYARD")
    print('Victor, a yard worker, steps into your path. "409. I know your real name."')
    print('"Hand me whatever papers you found. I can get you out tonight. No questions asked."')
    print("You never told him about the papers.")
    print("\n1. Accept Victor's deal.")
    print("2. Ask why he wants the documents.")
    print("3. Refuse and continue to the waiting area.")
    choice = get_choice(3, True)
    if choice == 0:
        return "menu"
    if choice == 1:
        spend_time(3)
        remove_item("Original Record")
        remove_item("Modified Record")
        remove_item("Payment Ledger")
        remove_item("Transfer Notice")
        add_item("Gate Pass")
        print('Victor: "Show this at the exit. You have my word."')
        log_event("Player accepted Victor's bargain.")
        return "exit_gate"
    elif choice == 2:
        spend_time(4)
        if "Payment Ledger" in inventory:
            print("You remember Victor’s name in the payment ledger. The warden paid him to find missing documents.")
            print("You realize he works for the warden. You keep your evidence and walk away.")
        else:
            print('Victor: "That is none of your business." His tone changes. You decide not to hand anything over.')
    else:
        spend_time(2)
        print("You keep everything you have found.")
    return "crossing"


def crossing():
    print("\nCHALLENGE 2: THE WAITING AREA")
    print("Staff are gathering prisoners for the bus. A board shows three waiting areas.")
    print("A note from a night worker reads: 'Meet me in an even-numbered zone that is NOT assigned to the transfer bus.'")
    print("\n1. Zone 2 - Transfer bus")
    print("2. Zone 3 - Visitor waiting")
    print("3. Zone 4 - Visitor waiting")
    print("4. Read the board again.")
    choice = get_choice(4, True)
    if choice == 0:
        return "menu"
    if choice == 3:
        spend_time(4)
        print("You reach the correct waiting area. Someone behind the exit desk waves you over.")
        log_event("Waiting area challenge completed.")
        return "exit_gate"
    elif choice == 4:
        spend_time(1)
        return "crossing"
    else:
        spend_time(5)
        raise_alert()
        print("Wrong waiting area. A staff member asks why you are there. You return to the board.")
        return "crossing"


def exit_gate():
    print("\nCHAPTER 6: THE EXIT GATE")
    print('Morgan, the gate clerk, leans closer. "I cut the power. I needed someone to get those records before the warden could erase them."')
    print('"I have been in touch with an inspector from outside the prison. She is waiting for proof."')
    print("Morgan tells you where the bus is headed: a secret prison that keeps people locked up without any official record.")
    print('"If we send her proof now, she can get help before the bus leaves. Otherwise, I can get you out, but I cannot guarantee you will be safe."')
    if "Gate Pass" in inventory:
        print('Morgan sees Victor\'s pass. "This is not a real release pass. Where did you get it?"')
    print("\n1. Send the evidence to the inspector.")
    print("2. Ask Morgan to help you leave without sending the evidence.")
    if "Gate Pass" in inventory:
        print("3. Use Victor's promised pass instead.")
        choice = get_choice(3, True)
    else:
        choice = get_choice(2, True)
    if choice == 0:
        return "menu"
    if choice == 1:
        if evidence_count() == 3:
            spend_time(5)
            print("Morgan prepares the three documents for the inspector.")
            return "justice"
        print("You still need three things: your original record, the changed record and the payment ledger.")
        print('Morgan shakes her head. "This is not enough to stop the bus. We need another plan."')
        return "exit_gate"
    elif choice == 2:
        spend_time(3)
        if trust >= 2:
            print('Morgan: "Reed and Nora said they will back you up. Here is how you can reach them."')
        else:
            print('Morgan: "Find someone who can confirm what happened to you."')
        return "fugitive"
    else:
        spend_time(2)
        return "betrayal"


# Endings

def show_ending(ending):
    print("\n==================================================")
    if ending == "justice":
        print("ENDING 1: JUSTICE")
        print("The inspector receives the original record, the altered record and the payment ledger.")
        print("Before the bus leaves, officers from outside the prison arrive. An investigation into the warden begins.")
        print("Weeks later, your real name and sentence are back on your record. This time, you walk out legally.")
        print("Elias and the other prisoners whose records were changed finally have a chance to go home.")
    elif ending == "fugitive":
        print("ENDING 2: THE FUGITIVE")
        print("Morgan helps you leave the prison and directs you to the outside investigator.")
        print("You are outside, but you have not been legally released. You still need to prove someone changed your identity.")
        print("You find a safe place for the night. Back at the prison, the bus is still going to leave.")
    elif ending == "betrayal":
        print("ENDING 3: BETRAYAL")
        print("Victor appears at the exit with the warden. The pass was a trap.")
        print('"You were never getting out," Victor says. You are taken back into custody.')
    else:
        print("ENDING 4: THE FORGOTTEN PRISONER")
        if alert >= 5:
            print("The security alert reaches its limit. Guards return you to custody.")
        else:
            print("The clock reaches 3:00 AM. The transfer begins before you can get help.")
        print("The bus takes you to the secret prison. As far as the official records are concerned, you have already gone home.")
    print("==================================================")
    log_event(f"Game ending: {ending}.")


def play_game():
    global current_room
    # Run the current room until the game ends.
    while True:
        if minutes <= 0 or alert >= 5:
            show_ending("forgotten")
            return
        show_status()
        if current_room == "cell_block":
            next_room = cell_block()
        elif current_room == "laundry_room":
            next_room = laundry_room()
        elif current_room == "guard_hallway":
            next_room = guard_hallway()
        elif current_room == "terminal":
            next_room = terminal()
        elif current_room == "records_room":
            next_room = records_room()
        elif current_room == "courtyard":
            next_room = courtyard()
        elif current_room == "crossing":
            next_room = crossing()
        else:
            next_room = exit_gate()
        # Check whether the player was caught before showing an ending.
        if minutes <= 0 or alert >= 5:
            show_ending("forgotten")
            return
        if next_room == "menu":
            return
        elif next_room in ROOMS:
            current_room = next_room
        else:
            show_ending(next_room)
            return


while True:
    print("\n=== BLACKOUT: PRISONER 409 ===")
    print("\n1. Start new game")
    print("2. Load saved game")
    print("3. How to play")
    print("4. View inventory")
    print("5. Quit")
    menu_choice = get_choice(5, False)
    if menu_choice == 1:
        reset_game()
        log_event("New game started.")
        introduction()
        play_game()
    elif menu_choice == 2:
        if load_game():
            play_game()
    elif menu_choice == 3:
        print("Choose a numbered option at each location.")
        print("Actions cost time. The transfer departs when time reaches zero.")
        print("An alert level of five means you are caught. Helping people earns trust.")
        print("Collect three evidence records for the strongest ending.")
        print("Type inv, status, save or menu during any story decision.")
    elif menu_choice == 4:
        show_inventory()
    else:
        log_event("Player quit.")
        print("Goodbye!")
        break
