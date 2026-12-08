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
  DEFAULT_SLOT_COUNT,
  GAME_CATEGORIES,
  SLOT_COUNT_OPTIONS,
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
  poolForCategory,
  setupModeHeadline,
  youtubeId,
  type AnyCriterion,
  type CatalogItem,
  type CatalogPools,
  type GameCategory,
  type SlotCount,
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

export function RankingGame({ pools }: RankingGameProps) {
  const [setupStep, setSetupStep] = useState<SetupStep>("category");
  const [category, setCategory] = useState<GameCategory>("football");
  const [criterion, setCriterion] = useState<AnyCriterion>("goals");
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

  const meta = CATEGORY_META[category];
  const isBoard = phase === "playing";
  const slotCount = slotCountChoice;
  const matchTarget = slotCountChoice;
  const tones = tonesForCount(slotCount);
  const matchSize = deck.length;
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

  const photoReadyPool = useMemo(() => {
    return photoReadyCount(poolForCategory(pools, category));
  }, [category, pools]);

  const positionLockedToGk =
    category === "football" && criterion === "cleanSheets";
  const effectiveFilter = resolvePositionFilter(
    filter,
    (criterion === "cleanSheets" ? "cleanSheets" : "goals") as RankingCriterion,
  );

  const setupEligibleCount = useMemo(() => {
    return filterEligible(
      pools,
      category,
      criterion,
      category === "football" ? effectiveFilter : "ALL",
    ).length;
  }, [category, criterion, effectiveFilter, pools]);

  const criterionCounts = useMemo(() => {
    const counts: Partial<Record<AnyCriterion, number>> = {};
    for (const choice of categoryCriteria) {
      counts[choice] = filterEligible(pools, category, choice, "ALL").length;
    }
    return counts;
  }, [category, categoryCriteria, pools]);

  const filterCounts = useMemo(() => {
    if (category !== "football") {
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
  }, [category, criterion, pools.football, positionLockedToGk]);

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

  function selectCategory(next: GameCategory) {
    setCategory(next);
    setSetupError(null);
    const nextCriteria = criteriaForCategory(next);
    setCriterion(nextCriteria[0] ?? "birthYear");
    setFilter("ALL");
    setSetupStep("mode");
  }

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
        pools.football,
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

    const eligible = filterEligible(pools, category, criterion, nextFilter);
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
      pools,
      category,
      criterion,
      slotCountChoice,
      nextFilter,
    );
    const note =
      drawn.length < matchTarget
        ? `Só há ${drawn.length} elegíveis — a partida usará todos eles.`
        : "Números ocultos. Monte a ordem vendo todos, depois confirme.";

    setDeck(drawn);
    setSlots(emptySlots(slotCountChoice));
    setSelectedId(null);
    setMessage(note);
    setSetupError(null);
    setRevealCount(0);
    setPhase("playing");
  }

  function selectTrayItem(item: CatalogItem) {
    if (phase !== "playing") {
      return;
    }
    setSelectedId((prev) => (prev === item.id ? null : item.id));
    setMessage(null);
  }

  function handleBoardSlotClick(slotIndex: number) {
    if (phase !== "playing") {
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
    if (phase !== "playing") {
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

  function returnToCategory() {
    setPhase("setup");
    setSetupStep("category");
    setDeck([]);
    setSlots(emptySlots(slotCountChoice));
    setSelectedId(null);
    setMessage(null);
    setSetupError(null);
    setRevealCount(0);
  }

  function returnToModeSetup() {
    setPhase("setup");
    setSetupStep("mode");
    setDeck([]);
    setSlots(emptySlots(slotCountChoice));
    setSelectedId(null);
    setMessage(null);
    setSetupError(null);
    setRevealCount(0);
  }

  const focusItem = selectedItem;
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
            Desafio por métrica — oito universos.
          </p>
        </header>
        <section className="category-grid" aria-label="Categorias">
          {GAME_CATEGORIES.map((id) => {
            const item = CATEGORY_META[id];
            const ready = photoReadyCount(poolForCategory(pools, id));
            return (
              <button
                key={id}
                type="button"
                className={`category-card cat-${id}`}
                data-category={id}
                onClick={() => selectCategory(id)}
              >
                <span className="category-wash" aria-hidden />
                <span className="category-head">
                  <span className="category-icon-wrap" aria-hidden>
                    <CategoryIcon category={id} />
                  </span>
                  <span className="category-copy">
                    <span className="eyebrow">{item.eyebrow}</span>
                    <strong>{item.label}</strong>
                  </span>
                </span>
                <small className="category-blurb">{item.tagline}</small>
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
                  <small>top {choice}</small>
                </button>
              );
            })}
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
                    {formatCriterionObjective(category, choice)}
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
      </div>
    );
  }

  return (
    <div
      className={`game-shell match-shell phase-${phase}`}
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
          . Top {slotCount} — veja todos, monte a ordem — números só na
          revelação.
        </p>
        <div className="meta-row">
          <span>{progressLabel}</span>
          {remainingLabel ? <span>{remainingLabel}</span> : null}
          <span>
            {filled}/{slotCount} slots
          </span>
          <span>{formatCriterionLabel(category, criterion)}</span>
        </div>
      </header>

      <p className="carousel-hint" aria-hidden="true">
        Deslize os slots →
      </p>
      <section
        ref={slotsRailRef}
        className={`slots-grid carousel-rail slots-${slotCount} ${
          phase === "reveal" ? "revealing" : ""
        } ${isBoard ? "board-slots" : ""}`}
        aria-label={`Ranking de ${slotCount}`}
      >
        {slots.map((slot, index) => {
          const tone = tones[index] ?? tones[0];
          const isFilled = slot !== null;
          const canInteractBoard = phase === "playing";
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
              disabled={phase === "reveal"}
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
                  ) : (
                    <small className="slot-stat is-hidden">
                      Toque para devolver
                    </small>
                  )}
                </>
              ) : (
                <>
                  <div className="slot-placeholder" />
                  <strong>Vazio</strong>
                  <small>
                    {selectedId
                      ? "Toque para colocar"
                      : "Selecione na bandeja"}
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
                  Toque num candidato, depois num slot. Toque num slot
                  preenchido para devolver ou reposicionar. Números continuam
                  ocultos.
                </p>
                <p className="carousel-hint tray-hint" aria-hidden="true">
                  Deslize a bandeja →
                </p>
              </div>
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

            <div className="actions board-actions sticky-actions">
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
              <div className="actions sticky-actions">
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
            <div className="actions sticky-actions">
              <button type="button" onClick={returnToModeSetup}>
                Nova partida
              </button>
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
            <div className="actions sticky-actions">
              <button type="button" onClick={returnToModeSetup}>
                Nova partida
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
