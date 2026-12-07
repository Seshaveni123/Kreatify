import { ArrowRight } from "lucide-react";
import { cn } from "@/lib/utils";

interface MotionButtonProps {
  label: string;
  variant?: "primary" | "secondary";
  className?: string;
}

/**
 * 21st.dev-inspired animated CTA button adapted to the Rosewood Clay theme.
 */
export function MotionButton({ label, variant = "primary", className }: MotionButtonProps) {
  const isPrimary = variant === "primary";
  return (
    <span
      className={cn(
        "group relative inline-flex h-13 min-w-[230px] cursor-pointer items-center rounded-full border p-1 transition-colors select-none",
        isPrimary
          ? "border-[#9A6164]/35 bg-[#F6F6EA]"
          : "border-[#8A7161]/35 bg-white",
        className
      )}
    >
      <span
        className={cn(
          "block h-11 w-11 rounded-full transition-all duration-500 ease-out group-hover:w-full",
          isPrimary ? "bg-[#9A6164]" : "bg-[#E2CBC0]"
        )}
        aria-hidden="true"
      />
      <span className="pointer-events-none absolute left-3.5 top-1/2 -translate-y-1/2 transition-transform duration-500 group-hover:translate-x-1.5">
        <ArrowRight
          className={cn("h-5 w-5", isPrimary ? "text-[#F6F6EA]" : "text-[#352C29]")}
        />
      </span>
      <span
        className={cn(
          "pointer-events-none relative z-10 flex-1 pl-4 pr-5 text-center text-sm font-semibold tracking-tight whitespace-nowrap transition-colors duration-500",
          isPrimary
            ? "text-[#352C29] group-hover:text-[#F6F6EA]"
            : "text-[#352C29]"
        )}
      >
        {label}
      </span>
    </span>
  );
}
