"use client";

import {
  useEffect,
  useMemo,
  useRef,
  useState,
  type CSSProperties,
} from "react";
import {
  CATEGORY_META,
  FAVORITES_DRAW,
  FAVORITES_SLOTS,
  GAME_CATEGORIES,
  METRIC_DRAW,
  METRIC_SLOTS,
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
  homeHeadline,
  isAscendingCriterion,
  isOrderedByMetric,
  matchHeadline,
  photoReadyCount,
  setupModeHeadline,
  youtubeId,
  type AnyCriterion,
  type CatalogItem,
  type CatalogPools,
  type GameCategory,
  type GameMode,
  type MetricPresentation,
} from "@/lib/catalog";
import { CategoryIcon } from "@/components/CategoryIcon";
import {
  PLAYER_POSITIONS,
  filterMatchPool,
  formatFilterLabel,
  formatPositionLabel,
  resolvePositionFilter,
  type PositionFilter,
  type RankingCriterion,
} from "@/lib/players";

type RankingGameProps = {
  pools: CatalogPools;
};

type SetupStep = "category" | "mode";
type GamePhase = "setup" | "playing" | "reveal" | "favoritesDone";

type SlotTone = { accent: string; label: string };

const METRIC_TONES: SlotTone[] = [
  { accent: "#c1121f", label: "1º" },
  { accent: "#f4a261", label: "2º" },
  { accent: "#2a9d8f", label: "3º" },
  { accent: "#264653", label: "4º" },
  { accent: "#7b2cbf", label: "5º" },
];

const FAVORITE_ACCENTS = [
  "#e63946",
  "#f77f00",
  "#fcbf49",
  "#2a9d8f",
  "#457b9d",
  "#1d3557",
  "#bc6c25",
  "#6a994e",
  "#9b2226",
  "#6d597a",
] as const;

const FAVORITE_TONES: SlotTone[] = FAVORITE_ACCENTS.map((accent, index) => ({
  accent,
  label: `${index + 1}º`,
}));

const FILTER_CHOICES: PositionFilter[] = ["ALL", ...PLAYER_POSITIONS];

/** Ambient card subtitle only — never ranking metrics (year, streams, etc.). */
function itemSubtitle(
  item: CatalogItem,
  category: GameCategory,
): string | null {
  if (category === "football" && "position" in item) {
    return formatPositionLabel(item.position);
  }
  return displaySubtitle(item, category);
}

/** Keep “top 10” unbroken when the headline includes it. */
function HeadlineTitle({ text }: { text: string }) {
  const match = /^(.*?)(top 10)(.*)$/i.exec(text);
  if (!match) {
    return <>{text}</>;
  }
  const [, before = "", keep = "", after = ""] = match;
  return (
    <>
      {before}
      <span className="title-keep">{keep}</span>
      {after}
    </>
  );
}

export function RankingGame({ pools }: RankingGameProps) {
  const [setupStep, setSetupStep] = useState<SetupStep>("category");
  const [category, setCategory] = useState<GameCategory>("football");
  const [mode, setMode] = useState<GameMode>("metric");
  const [presentation, setPresentation] =
    useState<MetricPresentation>("board");
  const [criterion, setCriterion] = useState<AnyCriterion>("goals");
  const [filter, setFilter] = useState<PositionFilter>("ALL");
  const [phase, setPhase] = useState<GamePhase>("setup");
  const [deck, setDeck] = useState<CatalogItem[]>([]);
  const [cursor, setCursor] = useState(0);
  const [slots, setSlots] = useState<Array<CatalogItem | null>>(() =>
    emptySlots("metric"),
  );
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [message, setMessage] = useState<string | null>(null);
  const [setupError, setSetupError] = useState<string | null>(null);
  const [revealCount, setRevealCount] = useState(0);
  const [celebrationActive, setCelebrationActive] = useState(false);

  const meta = CATEGORY_META[category];
  const isBoard =
    mode === "metric" && presentation === "board" && phase === "playing";
  const slotCount = mode === "favorites" ? FAVORITES_SLOTS : METRIC_SLOTS;
  const matchTarget = mode === "favorites" ? FAVORITES_DRAW : METRIC_DRAW;
  const tones = mode === "favorites" ? FAVORITE_TONES : METRIC_TONES;
  const matchSize = deck.length;
  const current = !isBoard ? (deck[cursor] ?? null) : null;
  const filled = countFilled(slots);
  const remaining = matchSize - cursor;
  const emptySlotCount = slotCount - filled;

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

  const photoReadyPool = useMemo(() => {
    if (category === "football") return photoReadyCount(pools.football);
    if (category === "actors") return photoReadyCount(pools.actors);
    if (category === "actresses") return photoReadyCount(pools.actresses);
    if (category === "films") return photoReadyCount(pools.films);
    return photoReadyCount(pools.songs);
  }, [category, pools]);

  const positionLockedToGk =
    category === "football" &&
    mode === "metric" &&
    criterion === "cleanSheets";
  const effectiveFilter = resolvePositionFilter(
    filter,
    (criterion === "cleanSheets" ? "cleanSheets" : "goals") as RankingCriterion,
  );

  const setupEligibleCount = useMemo(() => {
    if (mode === "favorites") {
      return filterEligible(pools, category, "favorites", "favorites").length;
    }
    return filterEligible(
      pools,
      category,
      criterion,
      "metric",
      category === "football" ? effectiveFilter : "ALL",
    ).length;
  }, [category, criterion, effectiveFilter, mode, pools]);

  const criterionCounts = useMemo(() => {
    if (mode !== "metric") {
      return null;
    }
    const counts: Partial<Record<AnyCriterion, number>> = {};
    for (const choice of categoryCriteria) {
      counts[choice] = filterEligible(
        pools,
        category,
        choice,
        "metric",
        "ALL",
      ).length;
    }
    return counts;
  }, [category, categoryCriteria, mode, pools]);

  const filterCounts = useMemo(() => {
    if (category !== "football" || mode !== "metric") {
      return null;
    }
    const footballCriterion = criterion as RankingCriterion;
    const base = filterMatchPool(pools.football, "ALL", footballCriterion);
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
  }, [category, criterion, mode, pools.football, positionLockedToGk]);

  const rankingCorrect = useMemo(() => {
    if (mode === "favorites" || placedItems.length !== slotCount) {
      return false;
    }
    return isOrderedByMetric(placedItems, category, criterion);
  }, [category, criterion, mode, placedItems, slotCount]);

  const slotCorrectness = useMemo(() => {
    if (mode === "favorites" || placedItems.length !== slotCount) {
      return Array.from({ length: slotCount }, () => false);
    }
    return getSlotCorrectness(placedItems, category, criterion);
  }, [category, criterion, mode, placedItems, slotCount]);

  const revealDone = phase === "reveal" && revealCount >= slotCount;
  const boardReady = isBoard && filled === slotCount;
  const perfectScore =
    revealDone && mode === "metric" && rankingCorrect;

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
      inline: "center",
      block: "nearest",
    });
  }, [phase, revealCount]);

  const celebrateVisible = perfectScore && celebrationActive;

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
        : mode === "favorites"
          ? "Favoritos — top 10"
          : "Escolha o critério";
    }
    if (phase === "favoritesDone") {
      return "Top 10 completo";
    }
    if (phase === "reveal") {
      return revealDone
        ? rankingCorrect
          ? "Ordem correta"
          : "Ordem incorreta"
        : "Revelando números…";
    }
    if (isBoard) {
      return boardReady
        ? "Ordem pronta — confirme"
        : `Monte o ranking · ${filled}/${slotCount}`;
    }
    return `Item ${cursor + 1} de ${matchSize}`;
  }, [
    boardReady,
    cursor,
    filled,
    isBoard,
    matchSize,
    mode,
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
    if (isBoard) {
      return tray.length === 1
        ? "1 na bandeja"
        : `${tray.length} na bandeja`;
    }
    if (mode === "favorites") {
      return `${remaining} restantes · ${filled}/${slotCount} no top`;
    }
    return remaining === 1
      ? "1 rodada restante"
      : `${remaining} rodadas restantes`;
  }, [
    filled,
    isBoard,
    mode,
    phase,
    remaining,
    slotCount,
    tray.length,
  ]);

  function selectCategory(next: GameCategory) {
    setCategory(next);
    setSetupError(null);
    const nextCriteria = criteriaForCategory(next);
    setCriterion(nextCriteria[0] ?? "birthYear");
    setFilter("ALL");
    setMode("metric");
    setPresentation("board");
    setSetupStep("mode");
  }

  function selectCriterion(next: AnyCriterion) {
    setCriterion(next);
    setMode("metric");
    setSetupError(null);
    if (next === "cleanSheets") {
      setFilter("GK");
    }
  }

  function selectFavorites() {
    setMode("favorites");
    setCriterion("favorites");
    setSetupError(null);
  }

  function beginMatch() {
    const activeMode = mode;
    const activeCriterion =
      activeMode === "favorites" ? "favorites" : criterion;
    const nextFilter =
      category === "football" && activeMode === "metric"
        ? resolvePositionFilter(filter, activeCriterion as RankingCriterion)
        : "ALL";

    if (category === "football" && activeMode === "metric") {
      const available = filterMatchPool(
        pools.football,
        nextFilter,
        activeCriterion as RankingCriterion,
      );
      if (available.length === 0) {
        setSetupError(
          `Não há itens disponíveis para ${formatCriterionLabel(category, activeCriterion)}.`,
        );
        return;
      }
      if (available.length < METRIC_SLOTS) {
        setSetupError(
          `Só há ${available.length} elegíveis. É preciso ao menos ${METRIC_SLOTS}.`,
        );
        return;
      }
      setFilter(nextFilter);
    }

    const eligible = filterEligible(
      pools,
      category,
      activeCriterion,
      activeMode,
      nextFilter,
    );
    const need =
      activeMode === "favorites" ? FAVORITES_SLOTS : METRIC_SLOTS;
    if (eligible.length === 0) {
      setSetupError("Não há itens disponíveis para esta combinação.");
      return;
    }
    if (eligible.length < need) {
      setSetupError(
        `Só há ${eligible.length} elegíveis. É preciso ao menos ${need}.`,
      );
      return;
    }

    const drawn = drawForMatch(
      pools,
      category,
      activeCriterion,
      activeMode,
      nextFilter,
    );
    const note =
      drawn.length < matchTarget
        ? `Só há ${drawn.length} elegíveis — a partida usará todos eles.`
        : activeMode === "metric" && presentation === "board"
          ? "Números ocultos. Monte a ordem vendo todos, depois confirme."
          : null;

    setDeck(drawn);
    setCursor(0);
    setSlots(emptySlots(activeMode));
    setSelectedId(null);
    setMessage(note);
    setSetupError(null);
    setRevealCount(0);
    setPhase("playing");
  }

  function finishIfReady(
    nextSlots: Array<CatalogItem | null>,
    nextCursor: number,
  ) {
    const nextFilled = countFilled(nextSlots);
    if (mode === "favorites") {
      // Never end early when Top 10 fills — present the full drawn list first.
      if (nextCursor < matchSize) {
        return;
      }
      if (nextFilled === FAVORITES_SLOTS) {
        setPhase("favoritesDone");
        return;
      }
      setMessage(
        `Lista completa (${matchSize}). Top com ${nextFilled}/${FAVORITES_SLOTS} — reinicie ou aceite com Nova partida.`,
      );
      setPhase("favoritesDone");
      return;
    }
    if (presentation === "board") {
      return;
    }
    if (nextCursor >= matchSize && nextFilled === METRIC_SLOTS) {
      setRevealCount(0);
      setPhase("reveal");
    }
  }

  function advanceAfterPlace(nextSlots: Array<CatalogItem | null>) {
    const nextCursor = cursor + 1;
    setCursor(nextCursor);
    setMessage(null);
    finishIfReady(nextSlots, nextCursor);
  }

  function placeInEmptySlot(slotIndex: number) {
    if (!current || phase !== "playing" || isBoard) {
      return;
    }
    const occupant = slots[slotIndex];
    if (occupant !== null && mode !== "favorites") {
      setMessage("Coloque em um espaço vazio.");
      return;
    }
    const nextSlots = [...slots];
    nextSlots[slotIndex] = current;
    setSlots(nextSlots);
    if (mode === "favorites" && occupant) {
      setMessage(`Trocou ${displayName(occupant)} por ${displayName(current)}.`);
    }
    advanceAfterPlace(nextSlots);
  }

  function selectTrayItem(item: CatalogItem) {
    if (phase !== "playing" || !isBoard) {
      return;
    }
    setSelectedId((prev) => (prev === item.id ? null : item.id));
    setMessage(null);
  }

  function handleBoardSlotClick(slotIndex: number) {
    if (phase !== "playing" || !isBoard) {
      return;
    }
    const occupant = slots[slotIndex];

    // No selection: clicking a filled slot returns it to the tray.
    if (!selectedId) {
      if (!occupant) {
        setMessage("Selecione um candidato na bandeja primeiro.");
        return;
      }
      const nextSlots = [...slots];
      nextSlots[slotIndex] = null;
      setSlots(nextSlots);
      setSelectedId(occupant.id);
      setMessage("Devolvido à seleção — coloque em outro slot ou deixe na bandeja.");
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
    if (!isBoard) {
      return;
    }
    if (filled !== slotCount) {
      setMessage(`Preencha os ${slotCount} slots antes de confirmar.`);
      return;
    }
    setSelectedId(null);
    setMessage(null);
    setRevealCount(0);
    setPhase("reveal");
  }

  function skipCurrent() {
    if (mode !== "favorites" || phase !== "playing" || !current) {
      return;
    }
    const nextCursor = cursor + 1;
    setCursor(nextCursor);
    setMessage("Pulado — escolha outro para o top 10.");
    finishIfReady(slots, nextCursor);
  }

  function returnToCategory() {
    setPhase("setup");
    setSetupStep("category");
    setDeck([]);
    setCursor(0);
    setSlots(emptySlots("metric"));
    setSelectedId(null);
    setMessage(null);
    setSetupError(null);
    setRevealCount(0);
  }

  function returnToModeSetup() {
    setPhase("setup");
    setSetupStep("mode");
    setDeck([]);
    setCursor(0);
    setSlots(emptySlots(mode));
    setSelectedId(null);
    setMessage(null);
    setSetupError(null);
    setRevealCount(0);
  }

  const focusItem = isBoard ? selectedItem : current;
  const focusYt = focusItem ? youtubeId(focusItem) : null;

  if (phase === "setup" && setupStep === "category") {
    return (
      <div
        className="game-shell setup-shell lobby-picker theme-lobby"
        data-category="lobby"
      >
        <header className="game-header hero-brand">
          <p className="eyebrow brand-mark">Blindly Ranked</p>
          <h1>{homeHeadline()}</h1>
          <p className="lede">
            Desafio por métrica ou favoritos — cinco universos.
          </p>
        </header>
        <section className="category-grid" aria-label="Categorias">
          {GAME_CATEGORIES.map((id) => {
            const item = CATEGORY_META[id];
            const ready =
              id === "football"
                ? photoReadyCount(pools.football)
                : id === "actors"
                  ? photoReadyCount(pools.actors)
                  : id === "actresses"
                    ? photoReadyCount(pools.actresses)
                    : id === "films"
                      ? photoReadyCount(pools.films)
                      : photoReadyCount(pools.songs);
            return (
              <button
                key={id}
                type="button"
                className={`category-card cat-${id}`}
                data-category={id}
                onClick={() => selectCategory(id)}
              >
                <span className="category-glow" aria-hidden />
                <span className="category-icon-wrap" aria-hidden>
                  <CategoryIcon category={id} />
                </span>
                <span className="eyebrow">{item.eyebrow}</span>
                <strong>{item.label}</strong>
                <small>{item.tagline}</small>
                <span className="category-meta">{ready}</span>
              </button>
            );
          })}
        </section>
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
          <h1>
            <HeadlineTitle text={setupModeHeadline(mode)} />
          </h1>
          <p className="lede setup-lede">
            {meta.tagline} · {setupEligibleCount} elegíveis
            {mode === "favorites" ? ` · ${photoReadyPool} com foto` : ""}
          </p>
        </header>

        <section className="setup-card" aria-label="Modo da partida">
          <div className="setup-card-head">
            <p className="eyebrow">Modo</p>
            <h2>Como quer jogar?</h2>
          </div>
          <div className="filter-grid criterion-grid" role="group">
            <button
              type="button"
              className={`filter-option ${mode === "metric" ? "selected" : ""}`}
              onClick={() => {
                setMode("metric");
                const first = categoryCriteria[0];
                if (first) {
                  setCriterion(first);
                }
                setSetupError(null);
              }}
            >
              <strong>Desafio por métrica</strong>
              <small>
                Sorteio de {METRIC_DRAW} · top {METRIC_SLOTS} · números ocultos
              </small>
            </button>
            <button
              type="button"
              className={`filter-option ${mode === "favorites" ? "selected" : ""}`}
              onClick={selectFavorites}
            >
              <strong>Escolher favoritos</strong>
              <small>
                Sorteio de {FAVORITES_DRAW} · top {FAVORITES_SLOTS} · vê todos ·
                pode trocar e pular
              </small>
            </button>
          </div>
        </section>

        {mode === "metric" ? (
          <>
            <section className="setup-card" aria-label="Apresentação">
              <div className="setup-card-head">
                <p className="eyebrow">Apresentação</p>
                <h2>Como ver os sorteados?</h2>
              </div>
              <div
                className="filter-grid criterion-grid"
                role="group"
                aria-label="Modo de apresentação"
              >
                <button
                  type="button"
                  className={`filter-option ${presentation === "sequential" ? "selected" : ""}`}
                  onClick={() => setPresentation("sequential")}
                >
                  <strong>Um por um</strong>
                  <small>
                    Aparecem em sequência — coloque cada um sem ver o restante
                  </small>
                </button>
                <button
                  type="button"
                  className={`filter-option ${presentation === "board" ? "selected" : ""}`}
                  onClick={() => setPresentation("board")}
                >
                  <strong>Ver todos</strong>
                  <small>
                    Lista completa visível — arrume nos slots e confirme a ordem
                  </small>
                </button>
              </div>
            </section>

            <section className="setup-card" aria-label="Critério do ranking">
              <div className="setup-card-head">
                <p className="eyebrow">Critério</p>
                <h2>O que ordenar?</h2>
              </div>
              <div
                className="filter-grid criterion-grid"
                role="group"
                aria-label="Escolher critério"
              >
                {categoryCriteria.map((choice) => {
                  const selected = criterion === choice && mode === "metric";
                  const count = criterionCounts?.[choice];
                  return (
                    <button
                      key={choice}
                      type="button"
                      className={`filter-option ${selected ? "selected" : ""}`}
                      onClick={() => selectCriterion(choice)}
                    >
                      <strong>{formatCriterionLabel(category, choice)}</strong>
                      <small>
                        {formatCriterionObjective(category, choice)}
                        {typeof count === "number" ? ` · ${count}` : ""}
                      </small>
                    </button>
                  );
                })}
              </div>
            </section>
          </>
        ) : (
          <section className="setup-card" aria-label="Regras de favoritos">
            <div className="setup-card-head">
              <p className="eyebrow">Favoritos</p>
              <h2>Sem placar certo</h2>
            </div>
            <p className="lede setup-lede">
              {FAVORITES_DRAW} itens · top {FAVORITES_SLOTS} · coloque, troque ou
              pule · termina no item {FAVORITES_DRAW}.
            </p>
          </section>
        )}

        {category === "football" && mode === "metric" && filterCounts ? (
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
        <div className="actions">
          <button type="button" className="ghost" onClick={returnToCategory}>
            Trocar categoria
          </button>
          <button type="button" onClick={beginMatch}>
            Começar partida
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="game-shell" data-category={category}>
      <div className="theme-atmosphere" aria-hidden />
      <header className="game-header">
        <p className="eyebrow brand-mark">Blindly Ranked</p>
        <p className="category-signal">{meta.label}</p>
        <h1>
          <HeadlineTitle text={matchHeadline(mode, category, criterion)} />
        </h1>
        <p className="lede">
          {mode === "favorites" ? (
            "Subjetivo: sem nota por números. Pule o que não for favorito."
          ) : isBoard ? (
            <>
              <strong>
                {formatCriterionObjective(category, criterion)}
              </strong>
              . Veja todos, monte a ordem — números só na revelação.
            </>
          ) : (
            <>
              <strong>
                {formatCriterionObjective(category, criterion)}
              </strong>
              . Números escondidos até o fim.
            </>
          )}
        </p>
        <div className="meta-row">
          <span>{progressLabel}</span>
          {remainingLabel ? <span>{remainingLabel}</span> : null}
          <span>
            {filled}/{slotCount} slots
          </span>
          <span>
            {mode === "favorites"
              ? "Favoritos"
              : presentation === "board"
                ? "Ver todos"
                : formatCriterionLabel(category, criterion)}
          </span>
        </div>
      </header>

      <section
        ref={slotsRailRef}
        className={`slots-grid carousel-rail ${mode === "favorites" ? "slots-10" : ""} ${
          phase === "reveal" ? "revealing" : ""
        } ${isBoard ? "board-slots" : ""}`}
        aria-label={`Ranking de ${slotCount}`}
      >
        {slots.map((slot, index) => {
          const tone = tones[index] ?? tones[0];
          const isFilled = slot !== null;
          const canPlaceSequential =
            phase === "playing" &&
            !isBoard &&
            Boolean(current) &&
            (mode === "favorites" || !isFilled);
          const canInteractBoard = phase === "playing" && isBoard;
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
              onClick={() => {
                if (isBoard) {
                  handleBoardSlotClick(index);
                  return;
                }
                placeInEmptySlot(index);
              }}
              disabled={
                phase === "reveal" ||
                phase === "favoritesDone" ||
                (!isBoard && !canPlaceSequential)
              }
            >
              <span className="slot-rank">{tone?.label}</span>
              {slot && revealed && mode !== "favorites" ? (
                <span
                  className={`slot-mark ${correctness ? "is-correct" : "is-wrong"}`}
                  aria-label={correctness ? "Posição correta" : "Posição incorreta"}
                >
                  {correctness ? "✓" : "✕"}
                </span>
              ) : null}
              {slot ? (
                <>
                  <img
                    src={slot.photo}
                    alt={displayName(slot)}
                    className="slot-photo"
                  />
                  <strong>{displayName(slot)}</strong>
                  {phase === "reveal" ? (
                    <small
                      className={`slot-stat ${revealed ? "is-visible" : "is-hidden"}`}
                    >
                      {revealed
                        ? formatMetricValue(slot, category, criterion)
                        : "???"}
                    </small>
                  ) : mode === "favorites" ? (
                    <small className="slot-stat is-hidden">
                      {current ? "Clique para trocar" : "Favorito"}
                    </small>
                  ) : (
                    <small className="slot-stat is-hidden">
                      {isBoard ? "Clique para devolver" : "Número oculto"}
                    </small>
                  )}
                </>
              ) : (
                <>
                  <div className="slot-placeholder" />
                  <strong>Vazio</strong>
                  <small>
                    {isBoard
                      ? selectedId
                        ? "Clique para colocar"
                        : "Selecione na bandeja"
                      : "Clique para colocar"}
                  </small>
                </>
              )}
            </button>
          );
        })}
      </section>

      <section className="stage">
        {isBoard ? (
          <div className="board-stage">
            <section className="candidate-tray" aria-label="Candidatos sorteados">
              <div className="tray-header">
                <p className="eyebrow">Bandeja</p>
                <h2>Ordenar vendo a lista</h2>
                <p className="hint">
                  Clique num candidato, depois num slot. Clique num slot
                  preenchido para devolver ou reposicionar. Números continuam
                  ocultos.
                </p>
              </div>
              <div className="tray-grid carousel-rail">
                {tray.map((item) => {
                  const selected = selectedId === item.id;
                  return (
                    <button
                      key={item.id}
                      type="button"
                      className={`tray-card ${selected ? "selected" : ""}`}
                      onClick={() => selectTrayItem(item)}
                    >
                      <img
                        src={item.photo}
                        alt={displayName(item)}
                        className="tray-photo"
                      />
                      <strong>{displayName(item)}</strong>
                      {itemSubtitle(item, category) ? (
                        <small>{itemSubtitle(item, category)}</small>
                      ) : null}
                    </button>
                  );
                })}
                {tray.length === 0 ? (
                  <p className="tray-empty">
                    Todos nos slots — ajuste a ordem ou confirme.
                  </p>
                ) : null}
              </div>
            </section>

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

            <div className="actions board-actions">
              {selectedId ? (
                <button
                  type="button"
                  className="ghost"
                  onClick={clearBoardSelection}
                >
                  Limpar seleção
                </button>
              ) : null}
              <button
                type="button"
                className="ghost"
                onClick={returnToModeSetup}
              >
                Sair
              </button>
              <button
                type="button"
                onClick={confirmBoardOrder}
                disabled={!boardReady}
              >
                Confirmar ordem
              </button>
            </div>
          </div>
        ) : null}

        {phase === "playing" && !isBoard && current ? (
          <div className="current-card">
            <div className="current-media">
              <img
                src={current.photo}
                alt={displayName(current)}
                className="current-photo"
              />
              {category === "songs" && focusYt ? (
                <div className="yt-embed">
                  <iframe
                    title={`YouTube ${displayName(current)}`}
                    src={`https://www.youtube.com/embed/${focusYt}`}
                    allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
                    allowFullScreen
                  />
                </div>
              ) : null}
            </div>
            <div className="current-copy">
              <p className="eyebrow">Agora em cena</p>
              <h2>{displayName(current)}</h2>
              {itemSubtitle(current, category) ? (
                <p className="position-label">
                  {itemSubtitle(current, category)}
                </p>
              ) : null}
              {mode === "metric" ? (
                <p className="objective-chip">
                  {formatCriterionObjective(category, criterion)}
                </p>
              ) : (
                <p className="objective-chip">
                  Top {FAVORITES_SLOTS} · item {cursor + 1}/{matchSize}
                </p>
              )}
              <p className="hint">
                {mode === "favorites"
                  ? emptySlotCount === 0
                    ? "Top 10 cheio — troque um slot, ou pule. A lista segue até o fim."
                    : `Opcional: coloque em um dos ${emptySlotCount} espaços, troque depois, ou pule.`
                  : emptySlotCount === 1
                    ? "Obrigatório: clique no espaço vazio acima."
                    : `Obrigatório: clique em um dos ${emptySlotCount} espaços vazios.`}
              </p>
              <div className="actions">
                {mode === "favorites" ? (
                  <button type="button" className="ghost" onClick={skipCurrent}>
                    Pular
                  </button>
                ) : null}
                <button
                  type="button"
                  className="ghost"
                  onClick={returnToModeSetup}
                >
                  Sair
                </button>
              </div>
            </div>
          </div>
        ) : null}

        {phase === "favoritesDone" ? (
          <div className="finish-card success">
            <h2>
              {filled === FAVORITES_SLOTS
                ? "Top 10 montado"
                : `Lista concluída · ${filled}/${FAVORITES_SLOTS}`}
            </h2>
            <p>
              Você viu os {matchSize} sorteados. Sem placar por estatística —
              este ranking é só o seu critério de favoritos.
            </p>
            <button type="button" onClick={returnToModeSetup}>
              Nova partida
            </button>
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
            <p>
              {rankingCorrect
                ? criterion === "firstFilmYear"
                  ? "Você ordenou de quem estreou antes para quem estreou depois."
                  : isAscendingCriterion(category, criterion)
                    ? "Você ordenou do mais antigo / mais velho para o mais novo."
                    : criterion === "heightCm"
                      ? "Você ordenou do mais alto para o mais baixo."
                      : `Você ordenou do maior para o menor em ${formatCriterionLabel(category, criterion).toLowerCase()}.`
                : criterion === "firstFilmYear"
                  ? "O 1º deveria ser quem estreou antes (menor ano)."
                  : isAscendingCriterion(category, criterion)
                    ? "O 1º deveria ser o mais antigo / mais velho."
                    : criterion === "heightCm"
                      ? "O 1º deveria ser o mais alto."
                      : `O 1º deveria ter o maior valor de ${formatCriterionLabel(category, criterion).toLowerCase()}.`}
            </p>
            <button type="button" onClick={returnToModeSetup}>
              Nova partida
            </button>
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

        {message ? <p className="banner">{message}</p> : null}
      </section>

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
