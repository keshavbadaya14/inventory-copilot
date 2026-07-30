"use client";

import {
  AlertCircle,
  AlertTriangle,
  CheckCircle2,
  Info,
} from "lucide-react";

import { DashboardAlert } from "@/types/dashboard";

interface Props {
  alerts: DashboardAlert[];
}

export default function DashboardAlerts({
  alerts,
}: Props) {
  function getAlertStyle(
    severity: string,
  ) {
    switch (severity.toLowerCase()) {
      case "critical":
        return {
          icon: AlertCircle,
          border:
            "border-red-200",
          bg: "bg-red-50",
          iconColor:
            "text-red-600",
          titleColor:
            "text-red-700",
        };

      case "warning":
        return {
          icon: AlertTriangle,
          border:
            "border-yellow-200",
          bg: "bg-yellow-50",
          iconColor:
            "text-yellow-600",
          titleColor:
            "text-yellow-700",
        };

      case "success":
        return {
          icon: CheckCircle2,
          border:
            "border-green-200",
          bg: "bg-green-50",
          iconColor:
            "text-green-600",
          titleColor:
            "text-green-700",
        };

      default:
        return {
          icon: Info,
          border:
            "border-blue-200",
          bg: "bg-blue-50",
          iconColor:
            "text-blue-600",
          titleColor:
            "text-blue-700",
        };
    }
  }

  return (
    <div className="rounded-xl border bg-white shadow-sm">
      <div className="border-b p-6">
        <h2 className="text-lg font-semibold">
          Alerts
        </h2>

        <p className="text-sm text-muted-foreground">
          Important notifications requiring attention.
        </p>
      </div>

      <div className="space-y-4 p-6">
        {alerts.length === 0 ? (
          <div className="rounded-lg border border-green-200 bg-green-50 p-4">
            <div className="flex items-center gap-3">
              <CheckCircle2 className="h-5 w-5 text-green-600" />

              <div>
                <p className="font-medium text-green-700">
                  Everything looks good!
                </p>

                <p className="text-sm text-green-600">
                  There are currently no active alerts.
                </p>
              </div>
            </div>
          </div>
        ) : (
          alerts.map(
            (alert, index) => {
              const style =
                getAlertStyle(
                  alert.severity,
                );

              const Icon =
                style.icon;

              return (
                <div
                  key={index}
                  className={`rounded-lg border p-4 ${style.border} ${style.bg}`}
                >
                  <div className="flex items-start gap-3">
                    <Icon
                      className={`mt-0.5 h-5 w-5 ${style.iconColor}`}
                    />

                    <div>
                      <h3
                        className={`font-semibold ${style.titleColor}`}
                      >
                        {alert.title}
                      </h3>

                      <p className="mt-1 text-sm text-muted-foreground">
                        {alert.message}
                      </p>
                    </div>
                  </div>
                </div>
              );
            },
          )
        )}
      </div>
    </div>
  );
}