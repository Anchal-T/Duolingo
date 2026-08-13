"""Seeded course content: one Spanish course, two units, four skills, eight lessons.

Every exercise type appears multiple times. ``is_distractor`` on word-bank
tokens and ``is_correct`` on options are correctness data: they are stored in
the database but never serialized into lesson-start payloads.

Accepted answers are stored pre-normalized (the seed author writes them
normalized); the evaluators normalize submitted text identically.
"""

from __future__ import annotations

from typing import Any

COURSE: dict[str, Any] = {
    "slug": "spanish",
    "title": "Spanish for English Speakers",
    "source_language": "English",
    "target_language": "Spanish",
    "units": [
        {
            "title": "Basics",
            "description": "Greetings, introductions, and everyday essentials.",
            "skills": [
                {
                    "slug": "phrases",
                    "title": "Phrases",
                    "icon": "wave",
                    "lessons": [
                        {
                            "title": "Greetings",
                            "exercises": [
                                {
                                    "type": "multiple_choice",
                                    "prompt": "How do you say “hello” in Spanish?",
                                    "instruction": "Choose the correct answer.",
                                    "explanation": "Hola means hello.",
                                    "options": [
                                        {"text": "Hola", "is_correct": True},
                                        {"text": "Adiós", "is_correct": False},
                                        {"text": "Gracias", "is_correct": False},
                                        {"text": "Por favor", "is_correct": False},
                                    ],
                                },
                                {
                                    "type": "translate",
                                    "prompt": "Translate “good morning” into Spanish.",
                                    "instruction": "Tap the words in the correct order.",
                                    "explanation": "Buenos días means good morning.",
                                    "word_bank": [
                                        {"text": "Buenos", "is_distractor": False},
                                        {"text": "días", "is_distractor": False},
                                        {"text": "Hola", "is_distractor": True},
                                        {"text": "noches", "is_distractor": True},
                                    ],
                                    "accepted": ["buenos días"],
                                },
                                {
                                    "type": "fill_blank",
                                    "prompt": "___ means “goodbye” in Spanish.",
                                    "instruction": "Type the missing word.",
                                    "explanation": "Adiós is goodbye.",
                                    "accepted": ["adiós", "adios"],
                                },
                                {
                                    "type": "type_answer",
                                    "prompt": "Type “thank you” in Spanish.",
                                    "instruction": "Type the translation.",
                                    "explanation": "Gracias means thank you.",
                                    "accepted": ["gracias"],
                                },
                                {
                                    "type": "match_pairs",
                                    "prompt": "Match each Spanish word to its English meaning.",
                                    "instruction": "Tap one item from each column.",
                                    "explanation": "These are the most useful basic greetings.",
                                    "pairs": [
                                        {"left": "Hola", "right": "Hello"},
                                        {"left": "Adiós", "right": "Goodbye"},
                                        {"left": "Gracias", "right": "Thank you"},
                                        {"left": "Sí", "right": "Yes"},
                                    ],
                                },
                            ],
                        },
                        {
                            "title": "Common phrases",
                            "exercises": [
                                {
                                    "type": "translate",
                                    "prompt": "Translate “please” into Spanish.",
                                    "instruction": "Tap the words in the correct order.",
                                    "explanation": "Por favor means please.",
                                    "word_bank": [
                                        {"text": "Por", "is_distractor": False},
                                        {"text": "favor", "is_distractor": False},
                                        {"text": "Hola", "is_distractor": True},
                                        {"text": "Gracias", "is_distractor": True},
                                    ],
                                    "accepted": ["por favor"],
                                },
                                {
                                    "type": "multiple_choice",
                                    "prompt": "What does “sí” mean?",
                                    "instruction": "Choose the correct answer.",
                                    "explanation": "Sí means yes.",
                                    "options": [
                                        {"text": "Yes", "is_correct": True},
                                        {"text": "No", "is_correct": False},
                                        {"text": "Maybe", "is_correct": False},
                                        {"text": "Please", "is_correct": False},
                                    ],
                                },
                                {
                                    "type": "match_pairs",
                                    "prompt": "Match each phrase to its English meaning.",
                                    "instruction": "Tap one item from each column.",
                                    "explanation": "These phrases cover polite everyday exchanges.",
                                    "pairs": [
                                        {"left": "Buenos días", "right": "Good morning"},
                                        {"left": "Buenas noches", "right": "Good night"},
                                        {"left": "Lo siento", "right": "I'm sorry"},
                                        {"left": "De nada", "right": "You're welcome"},
                                    ],
                                },
                                {
                                    "type": "fill_blank",
                                    "prompt": "___ means “you're welcome” in Spanish.",
                                    "instruction": "Type the missing phrase.",
                                    "explanation": "De nada is the standard reply to gracias.",
                                    "accepted": ["de nada"],
                                },
                            ],
                        },
                    ],
                },
                {
                    "slug": "basics",
                    "title": "Basics",
                    "icon": "star",
                    "lessons": [
                        {
                            "title": "Nouns",
                            "exercises": [
                                {
                                    "type": "multiple_choice",
                                    "prompt": "How do you say “man” in Spanish?",
                                    "instruction": "Choose the correct answer.",
                                    "explanation": "Hombre means man.",
                                    "options": [
                                        {"text": "Hombre", "is_correct": True},
                                        {"text": "Mujer", "is_correct": False},
                                        {"text": "Niño", "is_correct": False},
                                        {"text": "Casa", "is_correct": False},
                                    ],
                                },
                                {
                                    "type": "type_answer",
                                    "prompt": "Type “woman” in Spanish.",
                                    "instruction": "Type the translation.",
                                    "explanation": "Mujer means woman.",
                                    "accepted": ["mujer"],
                                },
                                {
                                    "type": "translate",
                                    "prompt": "Translate “the boy” into Spanish.",
                                    "instruction": "Tap the words in the correct order.",
                                    "explanation": "El niño means the boy.",
                                    "word_bank": [
                                        {"text": "El", "is_distractor": False},
                                        {"text": "niño", "is_distractor": False},
                                        {"text": "La", "is_distractor": True},
                                        {"text": "niña", "is_distractor": True},
                                    ],
                                    "accepted": ["el niño"],
                                },
                                {
                                    "type": "match_pairs",
                                    "prompt": "Match each noun to its English meaning.",
                                    "instruction": "Tap one item from each column.",
                                    "explanation": "Spanish nouns have grammatical gender.",
                                    "pairs": [
                                        {"left": "El hombre", "right": "The man"},
                                        {"left": "La mujer", "right": "The woman"},
                                        {"left": "El niño", "right": "The boy"},
                                        {"left": "La niña", "right": "The girl"},
                                    ],
                                },
                            ],
                        },
                        {
                            "title": "Plurals",
                            "exercises": [
                                {
                                    "type": "match_pairs",
                                    "prompt": "Match each plural to its English meaning.",
                                    "instruction": "Tap one item from each column.",
                                    "explanation": "Los/las mark plural nouns in Spanish.",
                                    "pairs": [
                                        {"left": "Los hombres", "right": "The men"},
                                        {"left": "Las mujeres", "right": "The women"},
                                        {"left": "Los niños", "right": "The boys"},
                                        {"left": "Las niñas", "right": "The girls"},
                                    ],
                                },
                                {
                                    "type": "fill_blank",
                                    "prompt": "___ means “houses” in Spanish.",
                                    "instruction": "Type the missing word.",
                                    "explanation": "Casa becomes casas in the plural.",
                                    "accepted": ["casas"],
                                },
                                {
                                    "type": "multiple_choice",
                                    "prompt": "What is the plural of “el libro” (the book)?",
                                    "instruction": "Choose the correct answer.",
                                    "explanation": "Add -s: los libros.",
                                    "options": [
                                        {"text": "Los libros", "is_correct": True},
                                        {"text": "El libros", "is_correct": False},
                                        {"text": "La libros", "is_correct": False},
                                        {"text": "Los libro", "is_correct": False},
                                    ],
                                },
                            ],
                        },
                    ],
                },
            ],
        },
        {
            "title": "Food & Travel",
            "description": "Ordering food and getting around.",
            "skills": [
                {
                    "slug": "food",
                    "title": "Food",
                    "icon": "apple",
                    "lessons": [
                        {
                            "title": "Meals",
                            "exercises": [
                                {
                                    "type": "translate",
                                    "prompt": "Translate “I eat bread” into Spanish.",
                                    "instruction": "Tap the words in the correct order.",
                                    "explanation": "Yo como pan means I eat bread.",
                                    "word_bank": [
                                        {"text": "Yo", "is_distractor": False},
                                        {"text": "como", "is_distractor": False},
                                        {"text": "pan", "is_distractor": False},
                                        {"text": "bebo", "is_distractor": True},
                                        {"text": "agua", "is_distractor": True},
                                    ],
                                    "accepted": ["yo como pan"],
                                },
                                {
                                    "type": "multiple_choice",
                                    "prompt": "How do you say “water” in Spanish?",
                                    "instruction": "Choose the correct answer.",
                                    "explanation": "Agua means water.",
                                    "options": [
                                        {"text": "Agua", "is_correct": True},
                                        {"text": "Pan", "is_correct": False},
                                        {"text": "Leche", "is_correct": False},
                                        {"text": "Café", "is_correct": False},
                                    ],
                                },
                                {
                                    "type": "fill_blank",
                                    "prompt": "___ means “milk” in Spanish.",
                                    "instruction": "Type the missing word.",
                                    "explanation": "Leche means milk.",
                                    "accepted": ["leche"],
                                },
                            ],
                        },
                        {
                            "title": "Drinks",
                            "exercises": [
                                {
                                    "type": "type_answer",
                                    "prompt": "Type “coffee” in Spanish.",
                                    "instruction": "Type the translation.",
                                    "explanation": "Café means coffee.",
                                    "accepted": ["café", "cafe"],
                                },
                                {
                                    "type": "match_pairs",
                                    "prompt": "Match each drink to its English meaning.",
                                    "instruction": "Tap one item from each column.",
                                    "explanation": "These are common drink words.",
                                    "pairs": [
                                        {"left": "Agua", "right": "Water"},
                                        {"left": "Leche", "right": "Milk"},
                                        {"left": "Café", "right": "Coffee"},
                                        {"left": "Jugo", "right": "Juice"},
                                    ],
                                },
                                {
                                    "type": "translate",
                                    "prompt": "Translate “I drink water” into Spanish.",
                                    "instruction": "Tap the words in the correct order.",
                                    "explanation": "Yo bebo agua means I drink water.",
                                    "word_bank": [
                                        {"text": "Yo", "is_distractor": False},
                                        {"text": "bebo", "is_distractor": False},
                                        {"text": "agua", "is_distractor": False},
                                        {"text": "como", "is_distractor": True},
                                        {"text": "pan", "is_distractor": True},
                                    ],
                                    "accepted": ["yo bebo agua"],
                                },
                            ],
                        },
                    ],
                },
                {
                    "slug": "travel",
                    "title": "Travel",
                    "icon": "plane",
                    "lessons": [
                        {
                            "title": "Directions",
                            "exercises": [
                                {
                                    "type": "multiple_choice",
                                    "prompt": "What does “izquierda” mean?",
                                    "instruction": "Choose the correct answer.",
                                    "explanation": "Izquierda means left.",
                                    "options": [
                                        {"text": "Left", "is_correct": True},
                                        {"text": "Right", "is_correct": False},
                                        {"text": "Straight", "is_correct": False},
                                        {"text": "Back", "is_correct": False},
                                    ],
                                },
                                {
                                    "type": "translate",
                                    "prompt": "Translate “the station” into Spanish.",
                                    "instruction": "Tap the words in the correct order.",
                                    "explanation": "La estación means the station.",
                                    "word_bank": [
                                        {"text": "La", "is_distractor": False},
                                        {"text": "estación", "is_distractor": False},
                                        {"text": "El", "is_distractor": True},
                                        {"text": "hotel", "is_distractor": True},
                                    ],
                                    "accepted": ["la estación", "la estacion"],
                                },
                                {
                                    "type": "match_pairs",
                                    "prompt": "Match each direction word to its English meaning.",
                                    "instruction": "Tap one item from each column.",
                                    "explanation": "These words help you get around.",
                                    "pairs": [
                                        {"left": "Izquierda", "right": "Left"},
                                        {"left": "Derecha", "right": "Right"},
                                        {"left": "Recto", "right": "Straight"},
                                        {"left": "Cerca", "right": "Near"},
                                    ],
                                },
                            ],
                        },
                        {
                            "title": "At the hotel",
                            "exercises": [
                                {
                                    "type": "fill_blank",
                                    "prompt": "___ means “hotel” in Spanish.",
                                    "instruction": "Type the missing word.",
                                    "explanation": "Hotel is the same word in Spanish.",
                                    "accepted": ["hotel"],
                                },
                                {
                                    "type": "type_answer",
                                    "prompt": "Type “room” in Spanish.",
                                    "instruction": "Type the translation.",
                                    "explanation": "Habitación means room.",
                                    "accepted": ["habitación", "habitacion"],
                                },
                                {
                                    "type": "multiple_choice",
                                    "prompt": "How do you say “the key” in Spanish?",
                                    "instruction": "Choose the correct answer.",
                                    "explanation": "Llave is feminine, so it takes la.",
                                    "options": [
                                        {"text": "La llave", "is_correct": True},
                                        {"text": "El llave", "is_correct": False},
                                        {"text": "La llavo", "is_correct": False},
                                        {"text": "El llavo", "is_correct": False},
                                    ],
                                },
                            ],
                        },
                    ],
                },
            ],
        },
    ],
}
