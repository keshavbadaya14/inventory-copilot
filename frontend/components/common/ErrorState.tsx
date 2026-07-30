interface ErrorStateProps {
  message?: string;
  onRetry?: () => void;
}

import { Button } from "@/components/ui/button";

export default function ErrorState({
  message = "Something went wrong.",
  onRetry,
}: ErrorStateProps) {
  return (
    <div className="rounded-lg border border-red-200 bg-red-50 p-10 text-center">

      <h2 className="text-xl font-semibold text-red-700">
        Failed to load data
      </h2>

      <p className="mt-2 text-red-600">
        {message}
      </p>

      {onRetry && (
        <Button
          className="mt-6"
          onClick={onRetry}
        >
          Try Again
        </Button>
      )}

    </div>
  );
}