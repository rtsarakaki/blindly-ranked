import type { GameCategory } from "@/lib/catalog";

type CategoryIconProps = {
  category: GameCategory;
  className?: string;
};

/** Distinctive line icons for universe cards — stroke inherits currentColor. */
export function CategoryIcon({ category, className }: CategoryIconProps) {
  const common = {
    viewBox: "0 0 48 48",
    fill: "none",
    xmlns: "http://www.w3.org/2000/svg",
    "aria-hidden": true as const,
    focusable: false as const,
    className: ["category-icon", `category-icon-${category}`, className]
      .filter(Boolean)
      .join(" "),
  };

  if (category === "football") {
    return (
      <svg {...common}>
        <circle cx="24" cy="24" r="16.5" stroke="currentColor" strokeWidth="1.75" />
        <path
          d="M24 7.5v6.2M24 34.3v6.2M7.5 24h6.2M34.3 24h6.2"
          stroke="currentColor"
          strokeWidth="1.4"
          strokeLinecap="round"
        />
        <path
          d="M24 18.2 28.6 21.5l-1.8 5.4h-5.6l-1.8-5.4L24 18.2Z"
          stroke="currentColor"
          strokeWidth="1.5"
          strokeLinejoin="round"
        />
        <path
          d="M24 18.2 19.8 14.4M24 18.2 28.2 14.4M26.8 26.9 31.4 29.8M21.2 26.9 16.6 29.8"
          stroke="currentColor"
          strokeWidth="1.35"
          strokeLinecap="round"
        />
      </svg>
    );
  }

  if (category === "actors") {
    return (
      <svg {...common}>
        <rect
          x="11"
          y="14"
          width="26"
          height="18"
          rx="2.5"
          stroke="currentColor"
          strokeWidth="1.75"
        />
        <path
          d="M11 18.5h26M17 14V10.5M23.5 14V9.5M31 14V10.5"
          stroke="currentColor"
          strokeWidth="1.55"
          strokeLinecap="round"
        />
        <path
          d="M18 27.5h4M26 27.5h4"
          stroke="currentColor"
          strokeWidth="1.55"
          strokeLinecap="round"
        />
        <circle cx="24" cy="23" r="2.2" fill="currentColor" />
      </svg>
    );
  }

  if (category === "actresses") {
    return (
      <svg {...common}>
        <path
          d="M24 9.5 26.4 16.8l7.8.7-5.9 5.1 1.8 7.6L24 26.6l-6.1 3.6 1.8-7.6-5.9-5.1 7.8-.7L24 9.5Z"
          stroke="currentColor"
          strokeWidth="1.7"
          strokeLinejoin="round"
        />
        <path
          d="M14 38.5c2.4-4.2 6.2-6.3 10-6.3s7.6 2.1 10 6.3"
          stroke="currentColor"
          strokeWidth="1.55"
          strokeLinecap="round"
        />
      </svg>
    );
  }

  if (category === "films") {
    return (
      <svg {...common}>
        <rect
          x="8.5"
          y="13"
          width="31"
          height="22"
          rx="3"
          stroke="currentColor"
          strokeWidth="1.75"
        />
        <path
          d="M14.5 13v22M33.5 13v22"
          stroke="currentColor"
          strokeWidth="1.55"
        />
        <path
          d="M14.5 17.5H11M14.5 22.5H11M14.5 27.5H11M14.5 32.5H11M37 17.5h-3.5M37 22.5h-3.5M37 27.5h-3.5M37 32.5h-3.5"
          stroke="currentColor"
          strokeWidth="1.45"
          strokeLinecap="round"
        />
        <path
          d="M20 21.5 28.5 24 20 26.5v-5Z"
          fill="currentColor"
          opacity="0.9"
        />
      </svg>
    );
  }

  return (
    <svg {...common}>
      <circle
        cx="22"
        cy="28"
        r="9.5"
        stroke="currentColor"
        strokeWidth="1.75"
      />
      <circle cx="22" cy="28" r="3" stroke="currentColor" strokeWidth="1.4" />
      <path
        d="M31.5 28V12.5l9-2.2V28"
        stroke="currentColor"
        strokeWidth="1.7"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
      <circle cx="40.5" cy="28" r="4.2" stroke="currentColor" strokeWidth="1.55" />
    </svg>
  );
}
