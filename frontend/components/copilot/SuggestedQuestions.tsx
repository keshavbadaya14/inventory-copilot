"use client";

import { ArrowUpRight } from "lucide-react";

interface Props {
  onSelect: (question: string) => void;
  disabled?: boolean;
}

const QUESTIONS = [
  {
    title: "Today's priorities",
    question: "What needs my attention today?",
  },
  {
    title: "Inventory risks",
    question: "What are the inventory risks right now for us?",
  },
  {
    title: "Stock by location",
    question: "Show me current stock by product and warehouse.",
  },
  {
    title: "Low stock",
    question: "Which products are below their reorder level?",
  },
  {
    title: "Overstock",
    question: "Which products are overstocked?",
  },
  {
    title: "Products",
    question: "List all the products.",
  },
  {
    title: "Warehouses",
    question: "List all the warehouses.",
  },
  {
    title: "Dead stock",
    question: "Which stock has had no recent movement?",
  },
  {
    title: "Warehouse transfers",
    question: "Can any stock be transferred between warehouses?",
  },
  {
    title: "Recent activity",
    question: "Show recent inventory transactions.",
  },
  {
    title: "Performance",
    question: "Summarize purchase and sales trends and top moving products.",
  },
];

export default function SuggestedQuestions({
  onSelect,
  disabled = false,
}: Props) {
  return (
    <div className="mx-auto w-full max-w-3xl">
      <h3 className="mb-3 text-sm font-semibold text-slate-700">
        Try one of these
      </h3>
      <div className="grid gap-2 sm:grid-cols-2">
        {QUESTIONS.map((item) => (
          <button
            key={item.question}
            type="button"
            disabled={disabled}
            onClick={() => onSelect(item.question)}
            className="group flex items-start justify-between gap-3 rounded-xl border border-slate-200 bg-white p-3.5 text-left transition hover:border-blue-300 hover:bg-blue-50/70 disabled:cursor-not-allowed disabled:opacity-50"
          >
            <span>
              <span className="block text-sm font-medium text-slate-800">
                {item.title}
              </span>
              <span className="mt-1 block text-xs leading-5 text-slate-500">
                {item.question}
              </span>
            </span>
            <ArrowUpRight
              size={16}
              aria-hidden="true"
              className="mt-0.5 shrink-0 text-slate-400 transition group-hover:text-blue-600"
            />
          </button>
        ))}
      </div>
    </div>
  );
}