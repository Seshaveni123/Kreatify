import React from "react";
import { cn } from "@/lib/utils";

export function Button({
  variant = "primary",
  size = "md",
  className,
  ...props
}: React.ButtonHTMLAttributes<HTMLButtonElement> & {
  variant?: "primary" | "secondary" | "outline" | "ghost" | "destructive";
  size?: "sm" | "md" | "lg";
}) {
  const base =
    "inline-flex items-center justify-center gap-2 rounded-xl font-medium transition-all focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#9A6164] disabled:opacity-50 disabled:pointer-events-none cursor-pointer";
  const variants = {
    primary: "bg-[#9A6164] text-[#F6F6EA] hover:bg-[#834F52] shadow-sm",
    secondary: "bg-[#E2CBC0] text-[#352C29] hover:bg-[#d5b8aa]",
    outline: "border border-[#8A7161]/40 bg-transparent text-[#352C29] hover:bg-[#E2CBC0]/35",
    ghost: "bg-transparent text-[#352C29] hover:bg-[#E2CBC0]/40",
    destructive: "bg-[#1E1C18] text-[#F6F6EA] hover:bg-[#352C29]",
  };
  const sizes = {
    sm: "h-8 px-3 text-xs",
    md: "h-10 px-4 text-sm",
    lg: "h-12 px-6 text-base",
  };
  return <button className={cn(base, variants[variant], sizes[size], className)} {...props} />;
}

export function Card({ className, ...props }: React.HTMLAttributes<HTMLDivElement>) {
  return (
    <div
      className={cn(
        "rounded-2xl border border-[#8A7161]/25 bg-[#FAF9F2] p-5 shadow-[0_2px_14px_rgba(53,44,41,0.04)]",
        className
      )}
      {...props}
    />
  );
}

export function Badge({
  variant = "default",
  className,
  ...props
}: React.HTMLAttributes<HTMLSpanElement> & {
  variant?: "default" | "rosewood" | "taupe" | "dark";
}) {
  const styles = {
    default: "bg-[#E2CBC0]/60 text-[#352C29] border border-[#8A7161]/25",
    rosewood: "bg-[#9A6164]/15 text-[#9A6164] border border-[#9A6164]/30",
    taupe: "bg-[#BCA89A]/25 text-[#352C29] border border-[#BCA89A]/40",
    dark: "bg-[#1E1C18] text-[#F6F6EA]",
  };
  return (
    <span
      className={cn("inline-flex items-center gap-1 rounded-full px-2.5 py-0.5 text-xs font-medium", styles[variant], className)}
      {...props}
    />
  );
}

export function Input({ className, ...props }: React.InputHTMLAttributes<HTMLInputElement>) {
  return (
    <input
      className={cn(
        "h-10 w-full rounded-xl border border-[#8A7161]/35 bg-[#F6F6EA] px-3.5 text-sm text-[#352C29] placeholder:text-[#806B60]/70 focus:border-[#9A6164] focus:outline-none focus:ring-2 focus:ring-[#9A6164]/20",
        className
      )}
      {...props}
    />
  );
}

export function Select({ className, ...props }: React.SelectHTMLAttributes<HTMLSelectElement>) {
  return (
    <select
      className={cn(
        "h-10 w-full rounded-xl border border-[#8A7161]/35 bg-[#F6F6EA] px-3 text-sm text-[#352C29] focus:border-[#9A6164] focus:outline-none focus:ring-2 focus:ring-[#9A6164]/20",
        className
      )}
      {...props}
    />
  );
}

export function EmptyState({
  title,
  description,
  action,
}: {
  title: string;
  description: string;
  action?: React.ReactNode;
}) {
  return (
    <Card className="flex flex-col items-center justify-center py-12 text-center">
      <h3 className="text-base font-semibold text-[#352C29]">{title}</h3>
      <p className="mt-1 max-w-md text-sm text-[#806B60]">{description}</p>
      {action && <div className="mt-4">{action}</div>}
    </Card>
  );
}

export function Skeleton({ className }: { className?: string }) {
  return <div className={cn("animate-pulse rounded-xl bg-[#E2CBC0]/45", className)} />;
}
