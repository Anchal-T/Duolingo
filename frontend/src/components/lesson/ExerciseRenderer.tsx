"use client";

import type { AnswerCommand, Exercise } from "@/lib/types";
import { MatchPairsWidget } from "@/components/lesson/widgets/MatchPairsWidget";
import { MultipleChoiceWidget } from "@/components/lesson/widgets/MultipleChoiceWidget";
import { TextInputWidget } from "@/components/lesson/widgets/TextInputWidget";
import { TranslateWidget } from "@/components/lesson/widgets/TranslateWidget";

interface ExerciseRendererProps {
  exercise: Exercise;
  disabled: boolean;
  onSubmit: (command: AnswerCommand) => void;
}

/**
 * Each widget owns only its input state and emits a normalized answer command.
 * The parent owns submission, feedback, progress, and navigation.
 */
export function ExerciseRenderer({ exercise, disabled, onSubmit }: ExerciseRendererProps) {
  switch (exercise.type) {
    case "multiple_choice":
      return <MultipleChoiceWidget exercise={exercise} disabled={disabled} onSubmit={onSubmit} />;
    case "translate":
      return <TranslateWidget exercise={exercise} disabled={disabled} onSubmit={onSubmit} />;
    case "match_pairs":
      return <MatchPairsWidget exercise={exercise} disabled={disabled} onSubmit={onSubmit} />;
    case "fill_blank":
      return (
        <TextInputWidget
          exercise={exercise}
          disabled={disabled}
          inline
          onSubmit={(text) => onSubmit({ type: "fill_blank", exercise_id: exercise.id, text })}
        />
      );
    case "type_answer":
      return (
        <TextInputWidget
          exercise={exercise}
          disabled={disabled}
          onSubmit={(text) => onSubmit({ type: "type_answer", exercise_id: exercise.id, text })}
        />
      );
    default:
      return null;
  }
}
