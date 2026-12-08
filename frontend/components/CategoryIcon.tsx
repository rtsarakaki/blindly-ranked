import type { GameCategory } from "@/lib/catalog";

type CategoryIconProps = {
  category: GameCategory;
  className?: string;
};

/** Bold silhouette icons for universe cards — stroke inherits currentColor. */
export function CategoryIcon({ category, className }: CategoryIconProps) {
  const common = {
    viewBox: "0 0 64 64",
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
        <circle cx="32" cy="32" r="22" stroke="currentColor" strokeWidth="2.4" />
        <path
          d="M32 10v8.5M32 45.5V54M10 32h8.5M45.5 32H54"
          stroke="currentColor"
          strokeWidth="1.8"
          strokeLinecap="round"
        />
        <path
          d="M32 22.5 39 27.5l-2.7 8.2H27.7L25 27.5 32 22.5Z"
          stroke="currentColor"
          strokeWidth="2.1"
          strokeLinejoin="round"
        />
        <path
          d="M32 22.5 26.2 16.8M32 22.5 37.8 16.8M36.3 35.7 42.8 40.5M27.7 35.7 21.2 40.5"
          stroke="currentColor"
          strokeWidth="1.9"
          strokeLinecap="round"
        />
      </svg>
    );
  }

  if (category === "actors") {
    return (
      <svg {...common}>
        <rect
          x="12"
          y="20"
          width="40"
          height="28"
          rx="3"
          stroke="currentColor"
          strokeWidth="2.4"
        />
        <path
          d="M12 27h40M20 20v-6.5M32 20v-8M44 20v-6.5"
          stroke="currentColor"
          strokeWidth="2.1"
          strokeLinecap="round"
        />
        <path
          d="M22 40h6M36 40h6"
          stroke="currentColor"
          strokeWidth="2.2"
          strokeLinecap="round"
        />
        <circle cx="32" cy="33.5" r="3.2" fill="currentColor" />
      </svg>
    );
  }

  if (category === "actresses") {
    return (
      <svg {...common}>
        <path
          d="M32 8.5 36.2 21.5l13.6 1.2-10.3 8.9 3.1 13.3L32 37.8 21.4 44.9l3.1-13.3-10.3-8.9 13.6-1.2L32 8.5Z"
          stroke="currentColor"
          strokeWidth="2.35"
          strokeLinejoin="round"
        />
        <path
          d="M16 54c3.6-6.2 9.2-9.4 16-9.4s12.4 3.2 16 9.4"
          stroke="currentColor"
          strokeWidth="2.1"
          strokeLinecap="round"
        />
      </svg>
    );
  }

  if (category === "films") {
    return (
      <svg {...common}>
        <rect
          x="8"
          y="16"
          width="48"
          height="32"
          rx="4"
          stroke="currentColor"
          strokeWidth="2.4"
        />
        <path
          d="M18 16v32M46 16v32"
          stroke="currentColor"
          strokeWidth="2.1"
        />
        <path
          d="M18 22H12M18 29H12M18 36H12M18 43H12M52 22h-6M52 29h-6M52 36h-6M52 43h-6"
          stroke="currentColor"
          strokeWidth="2"
          strokeLinecap="round"
        />
        <path
          d="M26 28.5 38 32 26 35.5v-7Z"
          fill="currentColor"
        />
      </svg>
    );
  }

  if (category === "songs") {
    return (
      <svg {...common}>
        <circle
          cx="28"
          cy="36"
          r="14"
          stroke="currentColor"
          strokeWidth="2.4"
        />
        <circle cx="28" cy="36" r="4.2" stroke="currentColor" strokeWidth="1.9" />
        <path
          d="M42 36V14.5l13-3.2V36"
          stroke="currentColor"
          strokeWidth="2.35"
          strokeLinecap="round"
          strokeLinejoin="round"
        />
        <circle cx="55" cy="36" r="5.5" stroke="currentColor" strokeWidth="2.1" />
      </svg>
    );
  }

  if (category === "countries") {
    return (
      <svg {...common}>
        <circle cx="32" cy="32" r="22" stroke="currentColor" strokeWidth="2.4" />
        <path
          d="M10 32h44M32 10c6.5 6.8 10 14.5 10 22s-3.5 15.2-10 22c-6.5-6.8-10-14.5-10-22s3.5-15.2 10-22Z"
          stroke="currentColor"
          strokeWidth="2.1"
          strokeLinejoin="round"
        />
        <path
          d="M14 22h36M14 42h36"
          stroke="currentColor"
          strokeWidth="1.7"
          strokeLinecap="round"
          opacity="0.85"
        />
      </svg>
    );
  }

  if (category === "bands") {
    return (
      <svg {...common}>
        <path
          d="M18 46V22l10-4v28"
          stroke="currentColor"
          strokeWidth="2.4"
          strokeLinecap="round"
          strokeLinejoin="round"
        />
        <circle cx="18" cy="48" r="5.5" stroke="currentColor" strokeWidth="2.1" />
        <circle cx="28" cy="48" r="5.5" stroke="currentColor" strokeWidth="2.1" />
        <path
          d="M42 16v28M42 16l10 4v8"
          stroke="currentColor"
          strokeWidth="2.3"
          strokeLinecap="round"
          strokeLinejoin="round"
        />
        <path
          d="M48 28c3.2 1.2 5.2 3.4 5.2 6.2 0 4.4-4.2 7.4-11.2 7.4"
          stroke="currentColor"
          strokeWidth="2"
          strokeLinecap="round"
        />
      </svg>
    );
  }

  if (category === "games") {
    return (
      <svg {...common}>
        <path
          d="M22 23h20c7.5 0 12 6.3 12 14.5S49.8 51 44.5 51c-4.2 0-5.8-5.5-12.5-5.5S23.7 51 19.5 51C14.2 51 10 45.7 10 37.5S14.5 23 22 23Z"
          stroke="currentColor"
          strokeWidth="2.4"
          strokeLinejoin="round"
        />
        <path
          d="M22 31v10M17 36h10"
          stroke="currentColor"
          strokeWidth="2.4"
          strokeLinecap="round"
        />
        <circle cx="42" cy="33" r="2.2" fill="currentColor" />
        <circle cx="47" cy="39" r="2.2" fill="currentColor" />
        <path
          d="M25 23 28 15h8l3 8"
          stroke="currentColor"
          strokeWidth="2.1"
          strokeLinecap="round"
          strokeLinejoin="round"
        />
      </svg>
    );
  }

  if (category === "heroes") {
    return (
      <svg {...common}>
        <path
          d="M32 7 47 15.5v17L32 57 17 32.5v-17L32 7Z"
          stroke="currentColor"
          strokeWidth="2.4"
          strokeLinejoin="round"
        />
        <path
          d="m32 16 4.2 9.2 10 .9-7.5 6.7 2.2 9.8L32 37.5l-8.9 5.1 2.2-9.8-7.5-6.7 10-.9L32 16Z"
          stroke="currentColor"
          strokeWidth="2.1"
          strokeLinejoin="round"
        />
      </svg>
    );
  }

  if (category === "elements") {
    return (
      <svg {...common}>
        <rect x="8" y="10" width="15" height="18" stroke="currentColor" strokeWidth="2.1" />
        <rect x="25" y="10" width="15" height="18" stroke="currentColor" strokeWidth="2.1" />
        <rect x="42" y="10" width="15" height="18" stroke="currentColor" strokeWidth="2.1" />
        <rect x="8" y="30" width="15" height="18" stroke="currentColor" strokeWidth="2.1" />
        <rect
          x="25"
          y="30"
          width="15"
          height="18"
          stroke="currentColor"
          strokeWidth="2.5"
          fill="currentColor"
          fillOpacity="0.22"
        />
        <rect x="42" y="30" width="15" height="18" stroke="currentColor" strokeWidth="2.1" />
      </svg>
    );
  }

  // clubs — stadium crest / shield
  return (
    <svg {...common}>
      <path
        d="M32 8 50 14v16c0 14-10.5 22.5-18 26-7.5-3.5-18-12-18-26V14L32 8Z"
        stroke="currentColor"
        strokeWidth="2.4"
        strokeLinejoin="round"
      />
      <circle cx="32" cy="30" r="9" stroke="currentColor" strokeWidth="2.1" />
      <path
        d="M32 24.5v11M26.5 30H37.5"
        stroke="currentColor"
        strokeWidth="1.9"
        strokeLinecap="round"
      />
    </svg>
  );
}
