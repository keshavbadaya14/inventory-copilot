"use client";

import { Sparkles } from "lucide-react";

interface Props {
  onSelect: (question: string) => void;
}

const QUESTIONS = [
  {
    title: "Inventory Summary",
    question: "Give me an overview of the current inventory.",
  },
  {
    title: "Low Stock Products",
    question: "Which products are below their reorder level?",
  },
  {
    title: "Warehouse Performance",
    question: "Which warehouse has the highest inventory value?",
  },
  {
    title: "Fast Moving Products",
    question: "Show me the top fast-moving products.",
  },
  {
    title: "Category Analytics",
    question: "Which product category contributes the most inventory value?",
  },
  {
    title: "Inventory Value",
    question: "What is the total inventory value?",
  },
  {
    title: "Sales Trends",
    question: "Summarize recent purchase and sales trends.",
  },
  {
    title: "Stock Health",
    question: "Are there any inventory risks I should know about?",
  },
];

export default function SuggestedQuestions({
  onSelect,
}: Props) {
  return (
    <div className="mx-auto max-w-5xl">
      <div className="mb-6 flex items-center gap-2">
        <Sparkles className="h-5 w-5 text-blue-600" />

        <h3 className="font-semibold">
          Try asking
        </h3>
      </div>

      <div className="grid gap-4 md:grid-cols-2">
        {QUESTIONS.map((item) => (
          <button
            key={item.question}
            onClick={() => onSelect(item.question)}
            className="rounded-xl border bg-white p-5 text-left transition-all hover:border-blue-500 hover:bg-blue-50 hover:shadow-md"
          >
            <h4 className="font-semibold">
              {item.title}
            </h4>

            <p className="mt-2 text-sm text-muted-foreground">
              {item.question}
            </p>
          </button>
        ))}
      </div>
    </div>
  );
}