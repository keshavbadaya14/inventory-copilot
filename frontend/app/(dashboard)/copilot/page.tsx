import ChatWindow from "@/components/copilot/ChatWindow";

export default function CopilotPage() {
  return (
    <div className="space-y-6">
      <div>
        <p className="text-sm font-medium text-blue-700">
          Inventory intelligence
        </p>
        <h1 className="mt-1 text-3xl font-bold tracking-tight">
          AI Copilot
        </h1>
        <p className="mt-2 max-w-2xl text-muted-foreground">
          Ask questions about your products, warehouses, stock levels, and
          inventory risks.
        </p>
      </div>

      <ChatWindow />
    </div>
  );
}
