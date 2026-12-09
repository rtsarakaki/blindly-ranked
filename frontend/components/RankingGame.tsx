"use client";

import {
  useEffect,
  useMemo,
  useRef,
  useState,
  useSyncExternalStore,
  type CSSProperties,
} from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import {
  CATEGORY_META,
  DEFAULT_SLOT_COUNT,
  FILL_CLOCK_URGENT_SECONDS,
  SLOT_COUNT_OPTIONS,
  fillLimitFor,
  formatClockSeconds,
  countFilled,
  criteriaForCategory,
  displayName,
  displaySubtitle,
  drawForMatch,
  emptySlots,
  filterEligible,
  formatCriterionLabel,
  formatCriterionObjective,
  formatMetricValue,
  getSlotCorrectness,
  categoryPath,
  homeHeadline,
  homeStatement,
  isAscendingCriterion,
  isOrderedByMetric,
  matchHeadline,
  setupModeHeadline,
  youtubeId,
  type AnyCriterion,
  type CatalogItem,
  type AnimalItem,
  type ElementItem,
  type FactItem,
  type RulerItem,
  type GameCategory,
  type SlotCount,
} from "@/lib/catalog";
import { CategoryIcon } from "@/components/CategoryIcon";
import { isMathLevel, mathLevelLabel, mathMixLabel, type MathItem } from "@/lib/math";
import {
  SERVER_LOBBY_SCORES,
  difficultyFactor,
  formatScore,
  formatScoreFactor,
  lobbyScoreSnapshot,
  persistMatchScore,
  subscribeScores,
} from "@/lib/score";
import { LegalLink } from "@/components/LegalLink";
import {
  PLAYER_POSITIONS,
  filterMatchPool,
  formatFilterLabel,
  formatPositionLabel,
  resolvePositionFilter,
  type Player,
  type PositionFilter,
  type RankingCriterion,
} from "@/lib/players";

type RankingGameProps = {
  /** Playable cards for the open category. The lobby does not receive them. */
  items?: CatalogItem[];
  /** When set, the page is that category's URL and setup starts on the challenge. */
  initialCategory?: GameCategory;
};

type LastAward = {
  awarded: number;
  correct: number;
  slots: number;
  elapsedSeconds: number;
  improved: boolean;
  leafBest: number;
  categoryScore: number;
  line: string;
  factor: number;
};

function openingCriterion(category: GameCategory | undefined): AnyCriterion {
  if (!category) {
    return "goals";
  }
  return criteriaForCategory(category)[0] ?? "birthYear";
}

type SetupStep = "category" | "mode";
type GamePhase = "setup" | "playing" | "reveal";

type SlotTone = { accent: string; label: string };

const SLOT_ACCENTS = [
  "#c1121f",
  "#f4a261",
  "#2a9d8f",
  "#264653",
  "#7b2cbf",
  "#e63946",
  "#457b9d",
  "#6a994e",
  "#bc6c25",
  "#9b2226",
] as const;

function tonesForCount(count: number): SlotTone[] {
  return Array.from({ length: count }, (_, index) => ({
    accent: SLOT_ACCENTS[index % SLOT_ACCENTS.length] ?? "#2a9d8f",
    label: `${index + 1}º`,
  }));
}

const FILTER_CHOICES: PositionFilter[] = ["ALL", ...PLAYER_POSITIONS];

/** Lobby rundown: related universes sit together and share one index color. */
const LOBBY_GROUPS: ReadonlyArray<{
  label: string;
  accent: string;
  mixed: boolean;
  ids: readonly GameCategory[];
}> = [
  {
    label: "Esportes",
    accent: "#3ddc97",
    mixed: false,
    ids: ["football", "clubs", "olympians"],
  },
  {
    label: "Cinema",
    accent: "#c9a227",
    mixed: false,
    ids: ["actors", "films"],
  },
  {
    label: "Música",
    accent: "#ff2e63",
    mixed: false,
    ids: ["songs", "bands", "singers"],
  },
  {
    label: "Conhecimento",
    accent: "#3d9aad",
    mixed: true,
    ids: ["elements", "math", "animals", "countries", "inventions", "facts", "rulers"],
  },
  {
    label: "Entretenimento",
    accent: "#46dcff",
    mixed: true,
    ids: ["games", "heroes"],
  },
];

/** Música fecha a primeira coluna. Entretenimento abre a segunda, acima de Conhecimento. */
const LOBBY_COLUMN_LABELS = [
  ["Esportes", "Cinema", "Música"],
  ["Entretenimento", "Conhecimento"],
] as const;

const LOBBY_COLUMNS = LOBBY_COLUMN_LABELS.map((labels) => {
  const groups = labels.map(
    (label) => LOBBY_GROUPS.find((group) => group.label === label)!,
  );
  return groups;
});

const LOBBY_COLUMN_ROWS = (() => {
  const flat = LOBBY_COLUMNS.flat();
  return LOBBY_COLUMNS.map((column) =>
    column.map((group) => {
      const start = flat
        .slice(0, flat.indexOf(group))
        .reduce((sum, item) => sum + item.ids.length, 0);
      return {
        ...group,
        rows: group.ids.map((id, index) => ({
          id,
          index: start + index + 1,
        })),
      };
    }),
  );
})();

/** Ambient card subtitle only — never ranking metrics (year, streams, etc.). */
function isElementCard(item: CatalogItem): item is ElementItem {
  return "symbol" in item && "atomicNumber" in item;
}

function isAnimalCard(item: CatalogItem): item is AnimalItem {
  return "weightKg" in item && "tag" in item;
}

function isMathCard(item: CatalogItem): item is MathItem {
  return "answer" in item && "tier" in item && "kind" in item;
}

function isFactCard(item: CatalogItem): item is FactItem {
  return "eventYear" in item && "era" in item;
}

function isRulerCard(item: CatalogItem): item is RulerItem {
  return "accessionYear" in item && "reignYears" in item && "territory" in item;
}

function factInitial(name: string): string {
  const first = Array.from(name.trim())[0] ?? "?";
  return first.toLocaleUpperCase("pt-BR");
}

function serverLobbyScores(): Record<GameCategory, number> {
  return SERVER_LOBBY_SCORES;
}

function awardLine(
  category: GameCategory,
  criterion: AnyCriterion,
  position: PositionFilter | null,
): string {
  if (category === "football") {
    return `${formatCriterionLabel(category, criterion)} · ${formatFilterLabel(position ?? "ALL")}`;
  }
  if (category === "math" && isMathLevel(criterion)) {
    return mathLevelLabel(criterion);
  }
  return formatCriterionLabel(category, criterion);
}

function itemSubtitle(
  item: CatalogItem,
  category: GameCategory,
): string | null {
  if (category === "football" && "position" in item) {
    return formatPositionLabel(item.position);
  }
  return displaySubtitle(item, category);
}

export function RankingGame({
  items = [],
  initialCategory,
}: RankingGameProps) {
  const router = useRouter();
  const [setupStep, setSetupStep] = useState<SetupStep>(
    initialCategory ? "mode" : "category",
  );
  const category = initialCategory ?? "football";
  const [criterion, setCriterion] = useState<AnyCriterion>(() =>
    openingCriterion(initialCategory),
  );
  const [slotCountChoice, setSlotCountChoice] =
    useState<SlotCount>(DEFAULT_SLOT_COUNT);
  const [filter, setFilter] = useState<PositionFilter>("ALL");
  const [phase, setPhase] = useState<GamePhase>("setup");
  const [deck, setDeck] = useState<CatalogItem[]>([]);
  const [slots, setSlots] = useState<Array<CatalogItem | null>>(() =>
    emptySlots(DEFAULT_SLOT_COUNT),
  );
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [message, setMessage] = useState<string | null>(null);
  const [setupError, setSetupError] = useState<string | null>(null);
  const [revealCount, setRevealCount] = useState(0);
  const [celebrationActive, setCelebrationActive] = useState(false);
  const [lastAward, setLastAward] = useState<LastAward | null>(null);
  const [secondsLeft, setSecondsLeft] = useState<number | null>(null);
  const categoryScores = useSyncExternalStore(
    subscribeScores,
    lobbyScoreSnapshot,
    serverLobbyScores,
  );
  const [timeExpired, setTimeExpired] = useState(false);
  const fillDeadlineRef = useRef<number | null>(null);

  const meta = CATEGORY_META[category];
  const isBoard = phase === "playing";
  const slotCount = slotCountChoice;
  const matchTarget = slotCountChoice;
  const tones = tonesForCount(slotCount);
  const filled = countFilled(slots);

  const placedIds = useMemo(() => {
    const ids = new Set<string>();
    for (const slot of slots) {
      if (slot) {
        ids.add(slot.id);
      }
    }
    return ids;
  }, [slots]);

  const tray = useMemo(
    () => deck.filter((item) => !placedIds.has(item.id)),
    [deck, placedIds],
  );

  const selectedItem = useMemo(() => {
    if (!selectedId) {
      return null;
    }
    return deck.find((item) => item.id === selectedId) ?? null;
  }, [deck, selectedId]);

  const placedItems = useMemo(
    () => slots.filter((slot): slot is CatalogItem => slot !== null),
    [slots],
  );

  const categoryCriteria = useMemo(
    () => criteriaForCategory(category),
    [category],
  );

  const positionLockedToGk =
    category === "football" && criterion === "cleanSheets";
  const effectiveFilter = resolvePositionFilter(
    filter,
    (criterion === "cleanSheets" ? "cleanSheets" : "goals") as RankingCriterion,
  );

  const setupEligibleCount = useMemo(() => {
    return filterEligible(
      items,
      category,
      criterion,
      category === "football" ? effectiveFilter : "ALL",
    ).length;
  }, [category, criterion, effectiveFilter, items]);

  const criterionCounts = useMemo(() => {
    const totals: Partial<Record<AnyCriterion, number>> = {};
    for (const choice of categoryCriteria) {
      totals[choice] = filterEligible(items, category, choice, "ALL").length;
    }
    return totals;
  }, [category, categoryCriteria, items]);

  const filterCounts = useMemo(() => {
    if (category !== "football") {
      return null;
    }
    const footballCriterion = criterion as RankingCriterion;
    const base = filterMatchPool(
      items as Player[],
      "ALL",
      footballCriterion,
    );
    const counts: Record<PositionFilter, number> = {
      ALL: base.length,
      GK: 0,
      DF: 0,
      MF: 0,
      FW: 0,
    };
    for (const player of base) {
      counts[player.position] += 1;
    }
    if (positionLockedToGk) {
      counts.ALL = counts.GK;
      counts.DF = 0;
      counts.MF = 0;
      counts.FW = 0;
    }
    return counts;
  }, [category, criterion, items, positionLockedToGk]);

  const rankingCorrect = useMemo(() => {
    if (placedItems.length !== slotCount) {
      return false;
    }
    return isOrderedByMetric(placedItems, category, criterion);
  }, [category, criterion, placedItems, slotCount]);

  const slotCorrectness = useMemo(() => {
    if (placedItems.length !== slotCount) {
      return Array.from({ length: slotCount }, () => false);
    }
    return getSlotCorrectness(placedItems, category, criterion);
  }, [category, criterion, placedItems, slotCount]);

  const revealDone = phase === "reveal" && revealCount >= slotCount;
  const boardReady = isBoard && filled === slotCount;
  const perfectScore = revealDone && rankingCorrect;

  const slotsRailRef = useRef<HTMLElement | null>(null);

  useEffect(() => {
    if (phase !== "reveal") {
      return;
    }
    if (revealCount >= slotCount) {
      return;
    }
    const timer = window.setTimeout(() => {
      setRevealCount((value) => value + 1);
    }, revealCount === 0 ? 350 : 520);
    return () => window.clearTimeout(timer);
  }, [phase, revealCount, slotCount]);

  /** On mobile carousel, keep the slot just revealed snapped into view. */
  useEffect(() => {
    if (phase !== "reveal" || revealCount < 1) {
      return;
    }
    if (
      typeof window === "undefined" ||
      !window.matchMedia("(max-width: 720px)").matches
    ) {
      return;
    }
    const rail = slotsRailRef.current;
    if (!rail) {
      return;
    }
    const activeIndex = revealCount - 1;
    const card = rail.querySelector(`[data-slot-index="${activeIndex}"]`);
    if (!(card instanceof HTMLElement)) {
      return;
    }
    card.scrollIntoView({
      behavior: "smooth",
      inline: "nearest",
      block: "center",
    });
  }, [phase, revealCount]);

  const celebrateVisible = perfectScore && celebrationActive;
  const clockUrgent =
    phase === "playing" &&
    !timeExpired &&
    secondsLeft !== null &&
    secondsLeft > 0 &&
    secondsLeft <= FILL_CLOCK_URGENT_SECONDS;

  useEffect(() => {
    if (phase !== "playing" || timeExpired) {
      return;
    }
    const deadline = fillDeadlineRef.current;
    if (deadline === null) {
      return;
    }

    const tick = () => {
      const remaining = Math.max(0, Math.ceil((deadline - Date.now()) / 1000));
      setSecondsLeft((current) => (current === remaining ? current : remaining));
      if (remaining > 0) {
        return;
      }
      setTimeExpired(true);
      setSelectedId(null);
      setMessage(null);
    };

    tick();
    const id = window.setInterval(tick, 250);
    return () => window.clearInterval(id);
  }, [phase, timeExpired]);

  useEffect(() => {
    if (!perfectScore) {
      return;
    }
    const show = window.setTimeout(() => {
      setCelebrationActive(true);
    }, 0);
    const hide = window.setTimeout(() => {
      setCelebrationActive(false);
    }, 2800);
    return () => {
      window.clearTimeout(show);
      window.clearTimeout(hide);
    };
  }, [perfectScore]);

  const progressLabel = useMemo(() => {
    if (phase === "setup") {
      return setupStep === "category"
        ? "Escolha a categoria"
        : "Escolha o critério";
    }
    if (phase === "reveal") {
      return revealDone
        ? rankingCorrect
          ? "Ordem correta"
          : "Ordem incorreta"
        : "Revelando números…";
    }
    return boardReady
      ? "Ordem pronta — confirme"
      : `Monte o ranking · ${filled}/${slotCount}`;
  }, [
    boardReady,
    filled,
    phase,
    rankingCorrect,
    revealDone,
    setupStep,
    slotCount,
  ]);

  const remainingLabel = useMemo(() => {
    if (phase !== "playing") {
      return null;
    }
    return tray.length === 1
      ? "1 na bandeja"
      : `${tray.length} na bandeja`;
  }, [phase, tray.length]);

  function selectCriterion(next: AnyCriterion) {
    setCriterion(next);
    setSetupError(null);
    if (next === "cleanSheets") {
      setFilter("GK");
    }
  }

  function beginMatch() {
    const nextFilter =
      category === "football"
        ? resolvePositionFilter(filter, criterion as RankingCriterion)
        : "ALL";

    if (category === "football") {
      const available = filterMatchPool(
        items as Player[],
        nextFilter,
        criterion as RankingCriterion,
      );
      if (available.length === 0) {
        setSetupError(
          `Não há itens disponíveis para ${formatCriterionLabel(category, criterion)}.`,
        );
        return;
      }
      if (available.length < slotCountChoice) {
        setSetupError(
          `Só há ${available.length} elegíveis. É preciso ao menos ${slotCountChoice}.`,
        );
        return;
      }
      setFilter(nextFilter);
    }

    const eligible = filterEligible(items, category, criterion, nextFilter);
    if (eligible.length === 0) {
      setSetupError("Não há itens disponíveis para esta combinação.");
      return;
    }
    if (eligible.length < slotCountChoice) {
      setSetupError(
        `Só há ${eligible.length} elegíveis. É preciso ao menos ${slotCountChoice}.`,
      );
      return;
    }

    const drawn = drawForMatch(
      items,
      category,
      criterion,
      slotCountChoice,
      nextFilter,
    );
    const note =
      drawn.length < matchTarget
        ? `Só há ${drawn.length} elegíveis — a partida usará todos eles.`
        : null;

    const limit = fillLimitFor(slotCountChoice, category, criterion);
    fillDeadlineRef.current = Date.now() + limit * 1000;
    setLastAward(null);
    setSecondsLeft(limit);
    setTimeExpired(false);
    setDeck(drawn);
    setSlots(emptySlots(slotCountChoice));
    setSelectedId(null);
    setMessage(note);
    setSetupError(null);
    setRevealCount(0);
    setPhase("playing");
  }

  function clearFillClock() {
    fillDeadlineRef.current = null;
    setSecondsLeft(null);
    setTimeExpired(false);
  }

  function selectTrayItem(item: CatalogItem) {
    if (phase !== "playing" || timeExpired) {
      return;
    }
    setSelectedId((prev) => (prev === item.id ? null : item.id));
    setMessage(null);
  }

  function handleBoardSlotClick(slotIndex: number) {
    if (phase !== "playing" || timeExpired) {
      return;
    }
    const occupant = slots[slotIndex];

    // No selection: clicking a filled slot returns it to the tray.
    if (!selectedId) {
      if (!occupant) {
        setMessage(
          category === "facts"
            ? "Toque um fato primeiro."
            : category === "rulers"
              ? "Toque um governante primeiro."
              : "Toque um rosto primeiro.",
        );
        return;
      }
      const nextSlots = [...slots];
      nextSlots[slotIndex] = null;
      setSlots(nextSlots);
      setSelectedId(occupant.id);
      setMessage(null);
      return;
    }

    const moving = deck.find((item) => item.id === selectedId);
    if (!moving) {
      setSelectedId(null);
      return;
    }

    const nextSlots = [...slots];
    const fromIndex = nextSlots.findIndex((slot) => slot?.id === selectedId);

    if (fromIndex === slotIndex) {
      // Same slot: return to tray.
      nextSlots[slotIndex] = null;
      setSlots(nextSlots);
      setSelectedId(null);
      setMessage(null);
      return;
    }

    if (fromIndex >= 0) {
      // Move between slots (swap if target occupied).
      nextSlots[fromIndex] = occupant;
      nextSlots[slotIndex] = moving;
    } else {
      // From tray into slot (bump occupant back to tray).
      nextSlots[slotIndex] = moving;
    }
    setSlots(nextSlots);
    setSelectedId(null);
    setMessage(null);
  }

  function clearBoardSelection() {
    setSelectedId(null);
    setMessage(null);
  }

  function confirmBoardOrder() {
    if (phase !== "playing" || timeExpired) {
      return;
    }
    if (filled !== slotCount) {
      setMessage(`Preencha os ${slotCount} slots antes de confirmar.`);
      return;
    }
    const limit = fillLimitFor(slotCount, category, criterion);
    const elapsed = secondsLeft === null ? limit : limit - secondsLeft;
    const correct = getSlotCorrectness(placedItems, category, criterion).filter(
      Boolean,
    ).length;
    const position = category === "football" ? effectiveFilter : null;
    const recorded = persistMatchScore({
      category,
      criterion,
      position,
      correct,
      slots: slotCount,
      elapsedSeconds: elapsed,
      limitSeconds: limit,
    });
    setLastAward({
      awarded: recorded.awarded,
      correct: recorded.correct,
      slots: recorded.slots,
      elapsedSeconds: recorded.elapsedSeconds,
      improved: recorded.improved,
      leafBest: recorded.leafBest,
      categoryScore: recorded.categoryScore,
      line: awardLine(category, criterion, position),
      factor: difficultyFactor(category, criterion),
    });
    setSelectedId(null);
    setMessage(null);
    setRevealCount(0);
    setPhase("reveal");
  }

  function returnToCategory() {
    setCelebrationActive(false);
    if (initialCategory) {
      router.push("/");
      return;
    }
    setPhase("setup");
    setSetupStep("category");
    setDeck([]);
    setSlots(emptySlots(slotCountChoice));
    setSelectedId(null);
    setMessage(null);
    setSetupError(null);
    setRevealCount(0);
    clearFillClock();
  }

  function returnToModeSetup() {
    setCelebrationActive(false);
    setPhase("setup");
    setSetupStep("mode");
    setDeck([]);
    setSlots(emptySlots(slotCountChoice));
    setSelectedId(null);
    setMessage(null);
    setSetupError(null);
    setRevealCount(0);
    clearFillClock();
  }

  function playAgain() {
    setCelebrationActive(false);
    beginMatch();
  }

  const focusItem = selectedItem;
  const focusYt = focusItem ? youtubeId(focusItem) : null;

  if (phase === "setup" && setupStep === "category") {
    return (
      <div
        className="game-shell setup-shell lobby-picker theme-lobby"
        data-category="lobby"
      >
        <header className="game-header hero-brand score-bug">
          <p className="eyebrow brand-mark">Blindly Ranked</p>
          <h1>{homeHeadline()}</h1>
          <p className="lede">{homeStatement()}</p>
        </header>
        <section className="running-order" aria-label="Categorias">
          {LOBBY_COLUMN_ROWS.map((column) => (
            <div key={column[0]?.label} className="running-column">
              {column.map((group) => (
                <div
                  key={group.label}
                  className={`running-group${group.mixed ? " is-mixed" : ""}`}
                  style={
                    {
                      ["--group-accent" as string]: group.accent,
                    } as CSSProperties
                  }
                >
                  <p className="running-group-label">{group.label}</p>
                  {group.rows.map(({ id, index }) => {
                    const item = CATEGORY_META[id];
                    const score = categoryScores[id] ?? 0;
                    return (
                      <Link
                        key={id}
                        href={categoryPath(id)}
                        className={`running-row cat-${id}`}
                        data-category={id}
                      >
                        <span className="running-index" aria-hidden="true">
                          {String(index).padStart(2, "0")}
                        </span>
                        <span className="running-icon" aria-hidden="true">
                          <CategoryIcon category={id} />
                        </span>
                        <span className="running-copy">
                          <strong>{item.label}</strong>
                          <small>{item.tagline}</small>
                        </span>
                        <span className="running-count">
                          {formatScore(score)}
                          <span className="running-count-label">pontos</span>
                        </span>
                      </Link>
                    );
                  })}
                </div>
              ))}
            </div>
          ))}
        </section>
        <LegalLink />
      </div>
    );
  }

  if (phase === "setup" && setupStep === "mode") {
    return (
      <div className="game-shell setup-shell" data-category={category}>
        <div className="theme-atmosphere" aria-hidden />
        <header className="game-header hero-brand">
          <p className="eyebrow brand-mark">Blindly Ranked</p>
          <p className="category-signal">{meta.label}</p>
          <h1>{setupModeHeadline()}</h1>
          <p className="lede setup-lede">
            {meta.tagline} · {setupEligibleCount} elegíveis
          </p>
        </header>

        <section className="setup-card" aria-label="Quantidade de espaços">
          <div className="setup-card-head">
            <p className="eyebrow">Espaços</p>
            <h2>Quantidade de espaços</h2>
          </div>
          <div
            className="filter-grid slot-count-grid"
            role="group"
            aria-label="Quantidade de espaços do ranking"
          >
            {SLOT_COUNT_OPTIONS.map((choice) => {
              const selected = slotCountChoice === choice;
              return (
                <button
                  key={choice}
                  type="button"
                  className={`filter-option ${selected ? "selected" : ""}`}
                  onClick={() => {
                    setSlotCountChoice(choice);
                    setSetupError(null);
                  }}
                >
                  <strong>{choice}</strong>
                  <small>
                    top {choice} ·{" "}
                    {formatClockSeconds(
                      fillLimitFor(choice, category, criterion),
                    )}
                  </small>
                </button>
              );
            })}
          </div>
        </section>

        <section
          className="setup-card"
          aria-label={category === "math" ? "Dificuldade da prova" : "Critério do ranking"}
        >
          <div className="setup-card-head">
            <p className="eyebrow">{category === "math" ? "Dificuldade" : "Critério"}</p>
            <h2>{category === "math" ? "Qual prova?" : "O que ordenar?"}</h2>
          </div>
          <div
            className="filter-grid criterion-grid"
            role="group"
            aria-label="Escolher critério"
          >
            {categoryCriteria.map((choice) => {
              const selected = criterion === choice;
              const count = criterionCounts[choice];
              return (
                <button
                  key={choice}
                  type="button"
                  className={`filter-option ${selected ? "selected" : ""}`}
                  onClick={() => selectCriterion(choice)}
                >
                  <strong>{formatCriterionLabel(category, choice)}</strong>
                  <small>
                    {category === "math" && isMathLevel(choice)
                      ? mathMixLabel(choice)
                      : formatCriterionObjective(category, choice)}
                    {typeof count === "number" ? ` · ${count}` : ""}
                  </small>
                </button>
              );
            })}
          </div>
        </section>

        {category === "football" && filterCounts ? (
          <section className="setup-card" aria-label="Filtro de posição">
            <div className="setup-card-head">
              <p className="eyebrow">Posição</p>
              <h2>Como quer sortear?</h2>
            </div>
            <div className="filter-grid filter-grid-compact" role="group">
              {FILTER_CHOICES.map((choice) => {
                const count = filterCounts[choice];
                const selected = effectiveFilter === choice;
                const disabled = positionLockedToGk && choice !== "GK";
                return (
                  <button
                    key={choice}
                    type="button"
                    className={`filter-option ${selected ? "selected" : ""}`}
                    disabled={disabled}
                    onClick={() => {
                      if (disabled) return;
                      setFilter(choice);
                      setSetupError(null);
                    }}
                  >
                    <strong>{formatFilterLabel(choice)}</strong>
                    <small>
                      {String(count)}
                    </small>
                  </button>
                );
              })}
            </div>
          </section>
        ) : null}

        {setupError ? <p className="banner">{setupError}</p> : null}
        <div className="actions sticky-actions">
          <button type="button" className="ghost" onClick={returnToCategory}>
            Trocar categoria
          </button>
          <button type="button" onClick={beginMatch}>
            Começar partida
          </button>
        </div>
        <LegalLink />
      </div>
    );
  }

  return (
    <div
      className={`game-shell match-shell phase-${phase}${
        clockUrgent ? " is-clock-urgent" : ""
      }${timeExpired ? " is-time-up" : ""}`}
      data-category={category}
    >
      <div className="theme-atmosphere" aria-hidden />
      <header className="game-header match-header">
        <div className="match-header-top">
          <p className="eyebrow brand-mark">Blindly Ranked</p>
          <p className="category-signal">{meta.label}</p>
        </div>
        <h1>{matchHeadline(category, criterion)}</h1>
        <p className="lede match-lede">
          <strong>{formatCriterionObjective(category, criterion)}</strong>
          {category === "math"
            ? `. Top ${slotCount} — resolva cada conta e monte a ordem. O resultado só aparece na revelação.`
            : category === "facts"
              ? `. Top ${slotCount} — leia os fatos e monte a ordem. O ano só aparece na revelação.`
              : category === "rulers"
                ? `. Top ${slotCount} — leia nome e território e monte a ordem. Posse e duração só aparecem na revelação.`
                : `. Top ${slotCount} — veja todos, monte a ordem — números só na revelação.`}
        </p>
        <div className="meta-row">
          <span>{progressLabel}</span>
          {remainingLabel ? <span>{remainingLabel}</span> : null}
          {phase === "playing" && secondsLeft !== null ? (
            <div
              className={`match-clock${clockUrgent ? " is-urgent" : ""}${
                timeExpired ? " is-expired" : ""
              }`}
              role="timer"
              aria-atomic="true"
              aria-label={
                timeExpired
                  ? "Desafio encerrado"
                  : `${formatClockSeconds(secondsLeft)} restantes para preencher`
              }
            >
              <span className="match-clock-label">
                {timeExpired ? "Esgotado" : "Tempo"}
              </span>
              <span className="match-clock-digits">
                {formatClockSeconds(secondsLeft)}
              </span>
            </div>
          ) : null}
          <span className="meta-count">
            {filled}/{slotCount}
          </span>
          <span>{formatCriterionLabel(category, criterion)}</span>
        </div>
        {timeExpired ? (
          <p className="time-up-flag" role="alert">
            Desafio encerrado.
          </p>
        ) : null}
      </header>

      <section
        ref={slotsRailRef}
        className={`slots-grid carousel-rail slots-${slotCount} ${
          phase === "reveal" ? "revealing" : ""
        } ${isBoard ? "board-slots" : ""}`}
        aria-label={`Ranking de ${slotCount}`}
        inert={timeExpired}
      >
        {slots.map((slot, index) => {
          const tone = tones[index] ?? tones[0];
          const isFilled = slot !== null;
          const canInteractBoard = phase === "playing" && !timeExpired;
          const revealed = phase === "reveal" && index < revealCount;
          const revealingNow =
            phase === "reveal" && revealCount > 0 && index === revealCount - 1;
          const correctness = slotCorrectness[index] ?? false;
          const slotSelected = Boolean(slot && selectedId === slot.id);
          return (
            <button
              key={`slot-${index}`}
              type="button"
              data-slot-index={index}
              className={[
                "rank-slot",
                isFilled ? "filled" : "empty",
                revealed ? "stat-revealed" : "",
                revealingNow ? "slot-revealing" : "",
                revealed && correctness ? "slot-correct" : "",
                revealed && !correctness ? "slot-wrong" : "",
                slotSelected ? "slot-selected" : "",
                canInteractBoard && selectedId && !isFilled
                  ? "slot-drop-target"
                  : "",
              ]
                .filter(Boolean)
                .join(" ")}
              style={
                {
                  ["--slot-accent" as string]: tone?.accent,
                  ["--reveal-delay" as string]: `${index * 80}ms`,
                } as CSSProperties
              }
              onClick={() => handleBoardSlotClick(index)}
              disabled={phase === "reveal" || timeExpired}
            >
              <span className="slot-rank">{tone?.label}</span>
              {slot && revealed ? (
                <span
                  className={`slot-mark ${correctness ? "is-correct" : "is-wrong"}`}
                  aria-label={correctness ? "Posição correta" : "Posição incorreta"}
                >
                  {correctness ? "✓" : "✕"}
                </span>
              ) : null}
              {slot ? (
                <>
                  {category === "math" && isMathCard(slot) ? null : category ===
                    "facts" && isFactCard(slot) ? (
                    <span className="element-cell fact-cell">
                      {factInitial(slot.name)}
                    </span>
                  ) : category === "rulers" && isRulerCard(slot) ? (
                    <span className="element-cell fact-cell">
                      {factInitial(slot.name)}
                    </span>
                  ) : category === "elements" && isElementCard(slot) ? (
                    <span className="element-cell">{slot.symbol}</span>
                  ) : category === "animals" && isAnimalCard(slot) && !slot.photo ? (
                    <span className="element-cell specimen-cell">{slot.tag}</span>
                  ) : (
                    <img
                      src={slot.photo}
                      alt={displayName(slot)}
                      className="slot-photo"
                    />
                  )}
                  <span className="slot-identity">
                    <strong>{displayName(slot)}</strong>
                    {itemSubtitle(slot, category) &&
                    (category === "football" ||
                      category === "math" ||
                      category === "rulers") ? (
                      <em className="slot-pos">{itemSubtitle(slot, category)}</em>
                    ) : null}
                    {phase !== "reveal" && !timeExpired ? (
                      <small className="slot-stat is-hidden">
                        Toque para devolver
                      </small>
                    ) : null}
                  </span>
                  {phase === "reveal" ? (
                    <small
                      className={`slot-stat ${revealed ? "is-visible" : "is-hidden"}`}
                    >
                      {revealed
                        ? formatMetricValue(slot, category, criterion)
                        : "???"}
                    </small>
                  ) : null}
                </>
              ) : (
                <>
                  <div className="slot-placeholder" />
                  <span className="slot-identity">
                    <strong>Vazio</strong>
                    {timeExpired ? null : (
                      <small>
                        {selectedId
                          ? "Toque para colocar"
                          : "Selecione na bandeja"}
                      </small>
                    )}
                  </span>
                </>
              )}
            </button>
          );
        })}
      </section>

      <section className="stage">
        {isBoard ? (
          <div className="board-stage">
            {focusItem && category === "songs" && focusYt ? (
              <div className="yt-embed board-yt">
                <iframe
                  title={`YouTube ${displayName(focusItem)}`}
                  src={`https://www.youtube.com/embed/${focusYt}`}
                  allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
                  allowFullScreen
                />
              </div>
            ) : null}

            <div className="play-dock">
            <section
              className="candidate-tray"
              aria-label="Candidatos sorteados"
              inert={timeExpired}
            >
              <div className="tray-header">
                <p className="eyebrow">Bandeja</p>
                <h2>
                  {category === "math"
                    ? "As contas da prova"
                    : category === "facts"
                      ? "A crônica da rodada"
                      : category === "rulers"
                        ? "A corte da rodada"
                        : "Ordenar vendo a lista"}
                </h2>
                <p className="hint">
                  {timeExpired
                    ? "Desafio encerrado."
                    : category === "math"
                      ? "Toque numa conta, depois numa linha. Toque numa linha preenchida para devolver ou reposicionar. O resultado continua oculto."
                      : category === "facts"
                        ? "Toque num fato, depois numa linha. Toque numa linha preenchida para devolver ou reposicionar. O ano continua oculto."
                        : category === "rulers"
                          ? "Toque num governante, depois numa linha. Toque numa linha preenchida para devolver ou reposicionar. Posse e duração continuam ocultas."
                          : "Toque num candidato, depois num slot. Toque num slot preenchido para devolver ou reposicionar. Números continuam ocultos."}
                </p>
                <p className="carousel-hint tray-hint" aria-hidden="true">
                  Deslize a bandeja →
                </p>
              </div>
              {timeExpired ? null : (
              <p className="dock-holding">
                {message
                  ? message
                  : selectedItem
                    ? `Na mão: ${displayName(selectedItem)}${
                        category === "football" && itemSubtitle(selectedItem, category)
                          ? `, ${itemSubtitle(selectedItem, category)}`
                          : ""
                      }. Toque a linha.`
                    : category === "math"
                      ? "Toque uma conta, depois a linha."
                      : category === "elements"
                      ? "Toque um elemento, depois a linha."
                      : category === "animals"
                        ? "Toque uma espécie, depois a linha."
                        : category === "facts"
                          ? "Toque um fato, depois a linha."
                          : category === "rulers"
                            ? "Toque um governante, depois a linha."
                            : "Toque um rosto, depois a linha."}
              </p>
              )}
              {tray.length === 0 ? (
                <p className="tray-empty">
                  Todos nos slots — ajuste a ordem ou confirme.
                </p>
              ) : (
              <div
                className={`tray-grid carousel-rail tray-${slotCount}`}
                style={
                  {
                    ["--tray-capacity" as string]: String(slotCount),
                  } as CSSProperties
                }
              >
                {tray.map((item) => {
                  const selected = selectedId === item.id;
                  return (
                    <button
                      key={item.id}
                      type="button"
                      className={`tray-card ${selected ? "selected" : ""}`}
                      onClick={() => selectTrayItem(item)}
                    >
                      {category === "math" && isMathCard(item) ? null : category ===
                        "facts" && isFactCard(item) ? null : category ===
                        "rulers" && isRulerCard(item) ? null : category ===
                        "elements" && isElementCard(item) ? (
                        <span className="element-cell">{item.symbol}</span>
                      ) : category === "animals" && isAnimalCard(item) && !item.photo ? (
                        <span className="element-cell specimen-cell">
                          {item.tag}
                        </span>
                      ) : (
                        <img
                          src={item.photo}
                          alt={displayName(item)}
                          className="tray-photo"
                        />
                      )}
                      <strong>{displayName(item)}</strong>
                      {itemSubtitle(item, category) ? (
                        <small>{itemSubtitle(item, category)}</small>
                      ) : null}
                    </button>
                  );
                })}
              </div>
              )}
            </section>

            <div className="actions board-actions sticky-actions">
              {selectedId ? (
                <button
                  type="button"
                  className="ghost"
                  onClick={clearBoardSelection}
                >
                  Soltar
                </button>
              ) : null}
              <button
                type="button"
                className="ghost"
                onClick={returnToCategory}
              >
                Trocar categoria
              </button>
              {timeExpired ? (
                <button type="button" onClick={playAgain}>
                  Jogar de novo
                </button>
              ) : (
                <button
                  type="button"
                  onClick={confirmBoardOrder}
                  disabled={!boardReady}
                >
                  Confirmar ordem
                </button>
              )}
            </div>
            </div>
          </div>
        ) : null}

        {revealDone ? (
          <div
            className={`finish-card ${rankingCorrect ? "success" : "warn"} ${
              perfectScore ? "perfect-finish" : ""
            }`}
          >
            <h2>
              {perfectScore
                ? meta.perfectTitle
                : rankingCorrect
                  ? "Ordem perfeita"
                  : "Quase — ordem errada"}
            </h2>
            {lastAward ? (
              <>
                <p className="finish-score">
                  <strong>{formatScore(lastAward.awarded)}</strong>
                  <small>
                    {lastAward.improved
                      ? "novo recorde desta linha"
                      : "não substitui o recorde"}
                  </small>
                </p>
                <p className="finish-score-note">
                  {lastAward.line}
                  {" · "}
                  {lastAward.correct} de {lastAward.slots} no lugar
                  {" · "}
                  {formatClockSeconds(lastAward.elapsedSeconds)}
                  {lastAward.factor > 1
                    ? ` · dificuldade ×${formatScoreFactor(lastAward.factor)}`
                    : ""}
                  {lastAward.improved
                    ? ""
                    : ` · recorde ${formatScore(lastAward.leafBest)}`}
                  {" · "}
                  média dos recordes {formatScore(lastAward.categoryScore)}
                </p>
              </>
            ) : null}
            <p>
              {rankingCorrect
                ? category === "math"
                  ? "Você ordenou do menor resultado para o maior."
                  : category === "facts"
                    ? "Você ordenou do acontecimento mais antigo para o mais recente."
                    : category === "rulers"
                      ? criterion === "reignYears"
                        ? "Você ordenou de quem governou mais tempo para quem governou menos."
                        : "Você ordenou de quem assumiu antes para quem assumiu depois."
                      : category === "elements"
                  ? `Você ordenou do menor para o maior ${formatCriterionLabel(category, criterion).toLowerCase()}.`
                  : criterion === "firstFilmYear"
                  ? "Você ordenou de quem estreou antes para quem estreou depois."
                  : criterion === "lastTitleYear"
                    ? "Você ordenou do título mais recente para o mais antigo."
                    : isAscendingCriterion(category, criterion)
                      ? "Você ordenou do mais antigo / mais velho para o mais novo."
                      : criterion === "heightCm"
                        ? "Você ordenou do mais alto para o mais baixo."
                        : criterion === "weightKg"
                          ? "Você ordenou do mais pesado para o mais leve."
                          : criterion === "speedKmh"
                            ? "Você ordenou do mais rápido para o mais lento."
                            : criterion === "lifespanYears"
                              ? "Você ordenou de quem vive mais para quem vive menos."
                              : criterion === "sizeM"
                                ? "Você ordenou do maior para o menor."
                                : `Você ordenou do maior para o menor em ${formatCriterionLabel(category, criterion).toLowerCase()}.`
                : category === "math"
                  ? "O 1º deveria ter o menor resultado."
                  : category === "facts"
                    ? "O 1º deveria ser o acontecimento mais antigo."
                    : category === "rulers"
                      ? criterion === "reignYears"
                        ? "O 1º deveria ser quem governou mais tempo."
                        : "O 1º deveria ser quem assumiu antes."
                      : category === "elements"
                  ? `O 1º deveria ter o menor ${formatCriterionLabel(category, criterion).toLowerCase()}.`
                  : criterion === "firstFilmYear"
                  ? "O 1º deveria ser quem estreou antes (menor ano)."
                  : criterion === "lastTitleYear"
                    ? "O 1º deveria ser o título mais recente."
                    : isAscendingCriterion(category, criterion)
                      ? "O 1º deveria ser o mais antigo / mais velho."
                      : criterion === "heightCm"
                        ? "O 1º deveria ser o mais alto."
                        : criterion === "weightKg"
                          ? "O 1º deveria ser o mais pesado."
                          : criterion === "speedKmh"
                            ? "O 1º deveria ser o mais rápido."
                            : criterion === "lifespanYears"
                              ? "O 1º deveria ser quem vive mais."
                              : criterion === "sizeM"
                                ? "O 1º deveria ser o maior."
                                : `O 1º deveria ter o maior valor de ${formatCriterionLabel(category, criterion).toLowerCase()}.`}
            </p>
            <div className="finish-actions" role="group" aria-label="Depois do placar">
              <button type="button" onClick={playAgain}>
                <span className="finish-index" aria-hidden="true">
                  01
                </span>
                <span className="finish-action-copy">
                  <strong>Jogar de novo</strong>
                  <small>Mesmas regras</small>
                </span>
              </button>
              <button type="button" onClick={returnToModeSetup}>
                <span className="finish-index" aria-hidden="true">
                  02
                </span>
                <span className="finish-action-copy">
                  <strong>Configurações</strong>
                  <small>
                    {category === "math" ? "Espaços e dificuldade" : "Espaços e critério"}
                  </small>
                </span>
              </button>
              <button type="button" onClick={returnToCategory}>
                <span className="finish-index" aria-hidden="true">
                  03
                </span>
                <span className="finish-action-copy">
                  <strong>Início</strong>
                  <small>Escolher outro universo</small>
                </span>
              </button>
            </div>
          </div>
        ) : null}

        {phase === "reveal" && !revealDone ? (
          <div className="finish-card reveal-pending">
            <h2>Placar entrando…</h2>
            <p>
              Revelando {formatCriterionLabel(category, criterion).toLowerCase()}{" "}
              slot a slot.
            </p>
          </div>
        ) : null}

        {message && phase !== "playing" ? (
          <p className="banner">{message}</p>
        ) : null}
      </section>

      <LegalLink />

      {celebrateVisible ? (
        <div className="celebration" aria-live="polite" aria-atomic="true">
          <div className="celebration-burst" aria-hidden>
            {Array.from({ length: 28 }, (_, index) => (
              <span
                key={`spark-${index}`}
                className="celebration-spark"
                style={
                  {
                    ["--spark-i" as string]: String(index),
                    ["--spark-x" as string]: `${((index * 37) % 100) - 50}%`,
                    ["--spark-delay" as string]: `${(index % 10) * 40}ms`,
                    ["--spark-hue" as string]: String((index * 47) % 360),
                  } as CSSProperties
                }
              />
            ))}
          </div>
          <p className="celebration-banner">
            <span className="eyebrow">Perfeito</span>
            <strong>{meta.perfectTitle}</strong>
          </p>
        </div>
      ) : null}
    </div>
  );
}
