import type { AnimalItem } from "@/lib/catalog";
import photoSources from "@/lib/animal-photo-sources.json";

type AnimalPhotoSource = {
  wikipediaTitle: string;
  photoSource: string;
};

const PHOTO_SOURCES: Record<string, AnimalPhotoSource> = photoSources;

/**
 * Fichas de campo. O número da ficha segue a ordem da lista (01–100)
 * e não é critério de ranking.
 * Tubarão-baleia entra na lista dos mamíferos com asterisco na fonte:
 * é peixe, então o grupo visível é Peixe.
 */
const ANIMAL_ROWS: ReadonlyArray<
  readonly [string, AnimalItem["group"], number, number, number, number]
> = [
  ["Elefante-africano", "Mamífero", 5000, 40, 65, 6],
  ["Elefante-asiático", "Mamífero", 4000, 25, 60, 5.5],
  ["Baleia-azul", "Mamífero", 120000, 32, 90, 27],
  ["Baleia-jubarte", "Mamífero", 30000, 27, 70, 15],
  ["Orca", "Mamífero", 4000, 56, 50, 7],
  ["Cachalote", "Mamífero", 35000, 35, 60, 16],
  ["Golfinho-nariz-de-garrafa", "Mamífero", 250, 35, 40, 3],
  ["Tubarão-baleia", "Peixe", 10000, 5, 80, 10],
  ["Leão", "Mamífero", 190, 80, 14, 2.5],
  ["Tigre", "Mamífero", 220, 60, 15, 3],
  ["Guepardo", "Mamífero", 50, 100, 12, 1.5],
  ["Leopardo", "Mamífero", 60, 58, 15, 1.8],
  ["Onça-pintada", "Mamífero", 90, 80, 15, 1.8],
  ["Puma", "Mamífero", 70, 70, 13, 2],
  ["Lobo-cinzento", "Mamífero", 40, 60, 8, 1.5],
  ["Raposa-vermelha", "Mamífero", 7, 50, 5, 0.9],
  ["Hiena-malhada", "Mamífero", 65, 60, 15, 1.6],
  ["Urso-polar", "Mamífero", 450, 40, 18, 2.5],
  ["Urso-pardo", "Mamífero", 300, 50, 25, 2.5],
  ["Panda-gigante", "Mamífero", 100, 32, 20, 1.5],
  ["Gorila", "Mamífero", 160, 40, 40, 1.7],
  ["Chimpanzé", "Mamífero", 50, 40, 40, 1.4],
  ["Orangotango", "Mamífero", 80, 10, 40, 1.4],
  ["Girafa", "Mamífero", 1000, 60, 25, 4.5],
  ["Hipopótamo", "Mamífero", 1500, 30, 40, 3.5],
  ["Rinoceronte-branco", "Mamífero", 2300, 50, 40, 3.8],
  ["Rinoceronte-negro", "Mamífero", 1200, 55, 35, 3.2],
  ["Zebra", "Mamífero", 300, 65, 25, 2.5],
  ["Cavalo", "Mamífero", 500, 70, 30, 2.4],
  ["Camelo", "Mamífero", 500, 65, 40, 3],
  ["Dromedário", "Mamífero", 500, 65, 40, 3],
  ["Búfalo-africano", "Mamífero", 700, 57, 25, 3],
  ["Bisão-americano", "Mamífero", 800, 55, 25, 3],
  ["Alce", "Mamífero", 450, 56, 20, 3],
  ["Canguru-vermelho", "Mamífero", 85, 70, 20, 1.8],
  ["Coala", "Mamífero", 10, 10, 15, 0.8],
  ["Capivara", "Mamífero", 55, 35, 10, 1.3],
  ["Anta-brasileira", "Mamífero", 200, 48, 25, 2],
  ["Tamanduá-bandeira", "Mamífero", 35, 30, 15, 2],
  ["Preguiça-de-três-dedos", "Mamífero", 5, 0.3, 20, 0.6],
  ["Avestruz", "Ave", 120, 70, 40, 2.5],
  ["Ema", "Ave", 25, 60, 20, 1.5],
  ["Pinguim-imperador", "Ave", 30, 9, 20, 1.2],
  ["Albatroz-errante", "Ave", 9, 127, 50, 1.3],
  ["Águia-real", "Ave", 5, 240, 30, 0.9],
  ["Falcão-peregrino", "Ave", 1, 320, 15, 0.5],
  ["Condor-dos-Andes", "Ave", 12, 88, 50, 1.2],
  ["Harpia", "Ave", 7, 80, 35, 1],
  ["Coruja-das-neves", "Ave", 2, 80, 10, 0.7],
  ["Arara-azul-grande", "Ave", 1.3, 55, 50, 1],
  ["Tucano-toco", "Ave", 0.6, 65, 20, 0.6],
  ["Flamingo", "Ave", 3, 60, 40, 1.3],
  ["Pelicano-branco", "Ave", 10, 65, 25, 1.7],
  ["Cisne-branco", "Ave", 12, 80, 20, 1.5],
  ["Pavão", "Ave", 5, 16, 20, 1.1],
  ["Papagaio-cinzento", "Ave", 0.5, 65, 50, 0.4],
  ["Beija-flor", "Ave", 0.004, 50, 5, 0.1],
  ["Pato-real", "Ave", 1.2, 90, 10, 0.6],
  ["Corvo", "Ave", 1, 50, 15, 0.6],
  ["Gaivota-prateada", "Ave", 1, 55, 20, 0.6],
  ["Crocodilo-de-água-salgada", "Réptil", 500, 29, 70, 5],
  ["Crocodilo-do-Nilo", "Réptil", 400, 30, 70, 4.5],
  ["Jacaré-açu", "Réptil", 300, 20, 50, 4],
  ["Dragão-de-Komodo", "Réptil", 70, 20, 30, 2.5],
  ["Iguana-verde", "Réptil", 5, 35, 20, 1.5],
  ["Jiboia", "Réptil", 30, 5, 25, 3],
  ["Sucuri-verde", "Réptil", 100, 8, 25, 5],
  ["Píton-reticulada", "Réptil", 75, 5, 25, 6],
  ["Naja-real", "Réptil", 6, 20, 20, 3.5],
  ["Cascavel", "Réptil", 2, 5, 20, 1.5],
  ["Tartaruga-de-couro", "Réptil", 400, 35, 50, 2],
  ["Tartaruga-verde", "Réptil", 160, 35, 80, 1.2],
  ["Tartaruga-gigante-de-Galápagos", "Réptil", 200, 0.3, 100, 1.2],
  ["Jabuti-piranga", "Réptil", 10, 0.5, 50, 0.5],
  ["Camaleão-pantera", "Réptil", 0.15, 0.5, 7, 0.5],
  ["Lagartixa-leopardo", "Réptil", 0.08, 8, 15, 0.25],
  ["Axolote", "Anfíbio", 0.1, 1, 15, 0.3],
  ["Salamandra-gigante-chinesa", "Anfíbio", 25, 2, 60, 1.2],
  ["Sapo-cururu", "Anfíbio", 1.5, 8, 10, 0.2],
  ["Rã-touro-americana", "Anfíbio", 0.5, 8, 10, 0.2],
  ["Tubarão-branco", "Peixe", 1000, 40, 70, 5],
  ["Tubarão-martelo", "Peixe", 230, 40, 30, 4],
  ["Tubarão-tigre", "Peixe", 600, 32, 35, 4],
  ["Tubarão-da-Groenlândia", "Peixe", 700, 2, 300, 5],
  ["Peixe-espada", "Peixe", 200, 100, 15, 3],
  ["Marlim-azul", "Peixe", 200, 80, 20, 4],
  ["Atum-rabilho", "Peixe", 250, 70, 20, 2.5],
  ["Peixe-lua", "Peixe", 1000, 3, 20, 2],
  ["Arraia-manta", "Peixe", 1000, 24, 45, 5],
  ["Peixe-serra", "Peixe", 300, 40, 30, 5],
  ["Pirarucu", "Peixe", 150, 20, 20, 2.5],
  ["Piranha-vermelha", "Peixe", 1.5, 25, 10, 0.3],
  ["Peixe-palhaço", "Peixe", 0.2, 5, 10, 0.15],
  ["Cavalo-marinho", "Peixe", 0.01, 0.02, 5, 0.15],
  ["Polvo-gigante-do-Pacífico", "Molusco", 15, 40, 5, 3],
  ["Lula-gigante", "Molusco", 275, 40, 5, 12],
  ["Água-viva-juba-de-leão", "Cnidário", 50, 8, 1, 2],
  ["Caranguejo-aranha-japonês", "Crustáceo", 20, 1, 100, 0.4],
  ["Lagosta-americana", "Crustáceo", 5, 18, 50, 0.6],
  ["Estrela-do-mar-girassol", "Equinodermo", 5, 0.1, 5, 1],
];

function slugify(name: string): string {
  return name
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-|-$/g, "");
}

export const ANIMALS: AnimalItem[] = ANIMAL_ROWS.map(
  ([name, group, weightKg, speedKmh, lifespanYears, sizeM], index) => {
    const id = slugify(name);
    const source = PHOTO_SOURCES[id];
    return {
      id,
      name,
      group,
      tag: String(index + 1).padStart(2, "0"),
      weightKg,
      speedKmh,
      lifespanYears,
      sizeM,
      photo: source ? `/assets/animals/photos/${id}.jpg` : "",
      photoOk: Boolean(source),
      photoSource: source?.photoSource ?? null,
    };
  },
);
