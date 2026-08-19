from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os

Base = declarative_base()

class Cards(Base):
    __tablename__ = 'flashcard'

    id = Column(Integer, primary_key=True)
    question = Column(String)
    answer = Column(String)
    box = Column(Integer)

db_name = 'flashcard.db'
db_path = f'./{db_name}'
engine = create_engine(f'sqlite:///{db_name}?check_same_thread=False')
Session = sessionmaker(bind=engine)
session = Session()

num_box = 3
box_list = []
for i in range(num_box):
    box_list.append([])

total_counter = num_box - 1

def clear_boxes():
    for box in box_list:
        box.clear()

def actions_before():
    if not os.path.exists(db_path):
        Base.metadata.create_all(engine)

def actions_after():
    print('\nBye!\n')

def chose_options(options):
    for value in options.values():
        print(f'{value["name"]}')
    return input()

def get_result_chooses(options, card=None):
    while True:
        answer = chose_options(options)
        if answer in options.keys():
            is_exit = options.get(answer).get('is_exit')
            if is_exit:
                return True
            else:
                if card is None:
                    options[answer]['action']()
                else:
                    options[answer]['action'](card)
                break
        else:
            print_wrong_option(answer)

    return False

def input_value(title) :
    while True:
        print(f'{title}')
        answer = input().strip()
        if answer:
            return answer

def print_wrong_option(wrong_key):
    print(f'\n{wrong_key} is not an option\n')

def add_new_flashcard():
    print('')
    question = input_value('Question:')
    answer = input_value('Answer:')

    new_card = Cards(question=question, answer=answer, box=0)
    session.add(new_card)
    session.commit()

def answer_correct(card):
    global num_box
    if card.box == num_box - 1:
        delete_flashcard_menu(card)
    else:
        card.box = card.box + 1
        session.commit()

def answer_wrong(card):
    if card.box == 0: return
    card.box = card.box - 1
    session.commit()

def print_answer(card):
    print(f'\nAnswer: {card.answer}')
    options = {
        'y': {'name': 'press "y" if your answer is correct:',
              'action': answer_correct,
              'is_exit': False},
        'n': {'name': 'press "n" if your answer is wrong:',
              'action': answer_wrong,
              'is_exit': False},
    }
    get_result_chooses(options, card)

def edit_flashcard_menu(card):
    print(f'current question: {card.question}')
    card.question = input_value('please write a new question:')

    print(f'current answer: {card.answer}')
    card.answer = input_value('please write a new answer:')

    session.commit()

def delete_flashcard_menu(card):
    session.delete(card)
    session.commit()

def update_flashcard_menu(card):
    options = {
        'd': {'name': 'press "d" to delete the flashcard:',
              'action': delete_flashcard_menu,
              'is_exit': False},
        'e': {'name': 'press "e" to edit the flashcard:',
              'action': edit_flashcard_menu,
              'is_exit': False},
    }
    get_result_chooses(options, card)

def practice_flashcards():
    options = {
        'y': {'name': 'press "y" to see the answer:',
              'action': print_answer,
              'is_exit': False},
        'n': {'name': 'press "n" to skip:',
              'is_exit': True},
        'u': {'name': 'press "u" to update:',
              'action': update_flashcard_menu,
              'is_exit': False},
    }

    global total_counter
    global num_box

    current_card_list = []
    while True:
        for i in range(total_counter, -1, -1):
            current_card_list = [*current_card_list, *box_list[i]]

        if current_card_list: break
        total_counter += 1
        num_box_to_show = total_counter % (num_box + 1)

    for card in current_card_list:
        print(f'\nQuestion: {card.question}')
        get_result_chooses(options, card)

    total_counter -= 1
    if total_counter == 0:
        total_counter = num_box - 1

def practice_flashcards_menu():
    clear_boxes()
    flashcards_list = session.query(Cards).all()
    if len(flashcards_list) == 0:
        print('\nThere is no flashcard to practice!')
    else:
        for card in flashcards_list:
            box_list[card.box].append(card)
        practice_flashcards()

def add_flashcards_menu():
    options = {
        '1': {'name': '1. Add a new flashcard',
              'action': add_new_flashcard,
              'is_exit': False},
        '2': {'name': '2. Exit',
              'is_exit': True},
    }
    while True:
        print('')
        break_learning = get_result_chooses(options)
        if break_learning: break

def main_menu():

    options = {
        '1': {'name': '1. Add flashcards',
              'action': add_flashcards_menu,
              'is_exit': False},
        '2': {'name': '2. Practice flashcards',
              'action': practice_flashcards_menu,
              'is_exit': False},
        '3': {'name': '3. Exit',
              'is_exit': True},
    }
    while True:
        print('')
        break_learning = get_result_chooses(options)
        if break_learning: break

actions_before()
main_menu()
actions_after()