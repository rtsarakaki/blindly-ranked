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

  if (category === "singers") {
    return (
      <svg {...common}>
        <rect
          x="24"
          y="8"
          width="16"
          height="26"
          rx="8"
          stroke="currentColor"
          strokeWidth="2.4"
        />
        <path
          d="M24 18.5h16"
          stroke="currentColor"
          strokeWidth="1.8"
          strokeLinecap="round"
        />
        <path
          d="M20 22c0 8.2 5.2 14.5 12 14.5S44 30.2 44 22"
          stroke="currentColor"
          strokeWidth="2.3"
          strokeLinecap="round"
        />
        <path
          d="M32 36.5V46M23 48h18"
          stroke="currentColor"
          strokeWidth="2.3"
          strokeLinecap="round"
        />
      </svg>
    );
  }

  if (category === "olympians") {
    return (
      <svg {...common}>
        <circle cx="32" cy="40" r="13" stroke="currentColor" strokeWidth="2.4" />
        <circle cx="32" cy="40" r="6.5" stroke="currentColor" strokeWidth="2" />
        <path
          d="M22 14h7.5L32 28l2.5-14H42"
          stroke="currentColor"
          strokeWidth="2.3"
          strokeLinejoin="round"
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

  if (category === "animals") {
    return (
      <svg {...common}>
        <path
          d="M20 34c1.2-9.5 8.4-16 16.2-16 1.4-6.2 7.4-10.2 13.6-8.2"
          stroke="currentColor"
          strokeWidth="2.35"
          strokeLinecap="round"
        />
        <path
          d="M46.5 14.5c6.8 2.2 10.2 9.2 8.4 16.2-1.1 4.2-4.2 7.2-8.2 8.4"
          stroke="currentColor"
          strokeWidth="2.35"
          strokeLinecap="round"
        />
        <path
          d="M18.5 34.5c-6.2 2.4-9.4 9.2-6.6 14.6 1.4 2.6 4 2.4 5.2-.4"
          stroke="currentColor"
          strokeWidth="2.35"
          strokeLinecap="round"
        />
        <path
          d="M22 46c6.5 3.2 18 4.2 28-1.5"
          stroke="currentColor"
          strokeWidth="2.35"
          strokeLinecap="round"
        />
        <path
          d="M24 47.5v7.5M34 48.5V56M44 45.5V56"
          stroke="currentColor"
          strokeWidth="2.3"
          strokeLinecap="round"
        />
        <path
          d="M28 24c5.5 1.6 8.2 8.4 4.6 13.6"
          stroke="currentColor"
          strokeWidth="2.15"
          strokeLinecap="round"
        />
        <circle cx="44.5" cy="22.5" r="1.35" fill="currentColor" />
      </svg>
    );
  }

  if (category === "inventions") {
    return (
      <svg {...common}>
        <circle cx="32" cy="34" r="9" stroke="currentColor" strokeWidth="2.4" />
        <circle cx="32" cy="34" r="3" fill="currentColor" />
        <path
          d="M32 12v7M32 49v7M14 34h7M43 34h7M19.2 21.2l5 5M39.8 41.8l5 5M44.8 21.2l-5 5M24.2 41.8l-5 5"
          stroke="currentColor"
          strokeWidth="2.3"
          strokeLinecap="round"
        />
        <path
          d="M24 10h16l-2.2 6H26.2L24 10Z"
          stroke="currentColor"
          strokeWidth="2.1"
          strokeLinejoin="round"
        />
      </svg>
    );
  }

  if (category === "rulers") {
    return (
      <svg {...common}>
        <path
          d="M14 42h36l-2.5 8H16.5L14 42Z"
          stroke="currentColor"
          strokeWidth="2.3"
          strokeLinejoin="round"
        />
        <path
          d="M14 42 18.5 24l8.5 10L32 14l5 20 8.5-10L50 42"
          stroke="currentColor"
          strokeWidth="2.3"
          strokeLinejoin="round"
          strokeLinecap="round"
        />
        <circle cx="18.5" cy="22" r="1.7" fill="currentColor" />
        <circle cx="32" cy="12.2" r="1.7" fill="currentColor" />
        <circle cx="45.5" cy="22" r="1.7" fill="currentColor" />
      </svg>
    );
  }

  if (category === "facts") {
    return (
      <svg {...common}>
        <path
          d="M32 12c-6.2 2.4-12.4 2.4-18.5 0v36c6.1 2.4 12.3 2.4 18.5 0 6.2 2.4 12.4 2.4 18.5 0V12c-6.1 2.4-12.3 2.4-18.5 0Z"
          stroke="currentColor"
          strokeWidth="2.3"
          strokeLinejoin="round"
        />
        <path d="M32 14.5v33.5" stroke="currentColor" strokeWidth="2" />
        <path
          d="M17.5 22h9M17.5 28.5h9M17.5 35h9M37.5 22h9M37.5 28.5h9M37.5 35h7"
          stroke="currentColor"
          strokeWidth="1.8"
          strokeLinecap="round"
        />
      </svg>
    );
  }

  if (category === "math") {
    return (
      <svg {...common}>
        <path
          d="M8 34h9l7 16L40 12h16"
          stroke="currentColor"
          strokeWidth="2.6"
          strokeLinejoin="round"
          strokeLinecap="round"
        />
        <path
          d="M14 50h8M44 50h8"
          stroke="currentColor"
          strokeWidth="2.2"
          strokeLinecap="round"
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
