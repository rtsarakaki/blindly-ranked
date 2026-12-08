import type { ElementItem } from "@/lib/catalog";

/**
 * Número de massa = A do isótopo principal.
 * Elementos naturais: isótopo mais abundante.
 * Sem isótopo estável: isótopo mais longevo (CIAAW / Nubase 2026).
 * Tecnécio usa 97, valor representativo da CIAAW; Tc-98 tem meia-vida equivalente.
 * Érbio usa 166 (mais abundante), não 168.
 */
const ELEMENT_ROWS: ReadonlyArray<readonly [string, string, number]> = [
  ["H", "Hidrogênio", 1],
  ["He", "Hélio", 4],
  ["Li", "Lítio", 7],
  ["Be", "Berílio", 9],
  ["B", "Boro", 11],
  ["C", "Carbono", 12],
  ["N", "Nitrogênio", 14],
  ["O", "Oxigênio", 16],
  ["F", "Flúor", 19],
  ["Ne", "Neônio", 20],
  ["Na", "Sódio", 23],
  ["Mg", "Magnésio", 24],
  ["Al", "Alumínio", 27],
  ["Si", "Silício", 28],
  ["P", "Fósforo", 31],
  ["S", "Enxofre", 32],
  ["Cl", "Cloro", 35],
  ["Ar", "Argônio", 40],
  ["K", "Potássio", 39],
  ["Ca", "Cálcio", 40],
  ["Sc", "Escândio", 45],
  ["Ti", "Titânio", 48],
  ["V", "Vanádio", 51],
  ["Cr", "Cromo", 52],
  ["Mn", "Manganês", 55],
  ["Fe", "Ferro", 56],
  ["Co", "Cobalto", 59],
  ["Ni", "Níquel", 58],
  ["Cu", "Cobre", 63],
  ["Zn", "Zinco", 64],
  ["Ga", "Gálio", 69],
  ["Ge", "Germânio", 74],
  ["As", "Arsênio", 75],
  ["Se", "Selênio", 80],
  ["Br", "Bromo", 79],
  ["Kr", "Criptônio", 84],
  ["Rb", "Rubídio", 85],
  ["Sr", "Estrôncio", 88],
  ["Y", "Ítrio", 89],
  ["Zr", "Zircônio", 90],
  ["Nb", "Nióbio", 93],
  ["Mo", "Molibdênio", 98],
  ["Tc", "Tecnécio", 97],
  ["Ru", "Rutênio", 102],
  ["Rh", "Ródio", 103],
  ["Pd", "Paládio", 106],
  ["Ag", "Prata", 107],
  ["Cd", "Cádmio", 114],
  ["In", "Índio", 115],
  ["Sn", "Estanho", 120],
  ["Sb", "Antimônio", 121],
  ["Te", "Telúrio", 130],
  ["I", "Iodo", 127],
  ["Xe", "Xenônio", 132],
  ["Cs", "Césio", 133],
  ["Ba", "Bário", 138],
  ["La", "Lantânio", 139],
  ["Ce", "Cério", 140],
  ["Pr", "Praseodímio", 141],
  ["Nd", "Neodímio", 142],
  ["Pm", "Promécio", 145],
  ["Sm", "Samário", 152],
  ["Eu", "Európio", 153],
  ["Gd", "Gadolínio", 158],
  ["Tb", "Térbio", 159],
  ["Dy", "Disprósio", 164],
  ["Ho", "Hólmio", 165],
  ["Er", "Érbio", 166],
  ["Tm", "Túlio", 169],
  ["Yb", "Itérbio", 174],
  ["Lu", "Lutécio", 175],
  ["Hf", "Háfnio", 180],
  ["Ta", "Tântalo", 181],
  ["W", "Tungstênio", 184],
  ["Re", "Rênio", 187],
  ["Os", "Ósmio", 192],
  ["Ir", "Irídio", 193],
  ["Pt", "Platina", 195],
  ["Au", "Ouro", 197],
  ["Hg", "Mercúrio", 202],
  ["Tl", "Tálio", 205],
  ["Pb", "Chumbo", 208],
  ["Bi", "Bismuto", 209],
  ["Po", "Polônio", 209],
  ["At", "Astato", 210],
  ["Rn", "Radônio", 222],
  ["Fr", "Frâncio", 223],
  ["Ra", "Rádio", 226],
  ["Ac", "Actínio", 227],
  ["Th", "Tório", 232],
  ["Pa", "Protactínio", 231],
  ["U", "Urânio", 238],
  ["Np", "Netúnio", 237],
  ["Pu", "Plutônio", 244],
  ["Am", "Amerício", 243],
  ["Cm", "Cúrio", 247],
  ["Bk", "Berquélio", 247],
  ["Cf", "Califórnio", 251],
  ["Es", "Einstênio", 252],
  ["Fm", "Férmio", 257],
  ["Md", "Mendelévio", 258],
  ["No", "Nobélio", 259],
  ["Lr", "Laurêncio", 266],
  ["Rf", "Rutherfórdio", 267],
  ["Db", "Dúbnio", 268],
  ["Sg", "Seabórgio", 269],
  ["Bh", "Bóhrio", 270],
  ["Hs", "Hássio", 271],
  ["Mt", "Meitnério", 276],
  ["Ds", "Darmstácio", 282],
  ["Rg", "Roentgênio", 282],
  ["Cn", "Copernício", 286],
  ["Nh", "Nihônio", 286],
  ["Fl", "Fleróvio", 291],
  ["Mc", "Moscóvio", 286],
  ["Lv", "Livermório", 293],
  ["Ts", "Tenesso", 294],
  ["Og", "Oganessônio", 295],
];

function familyOf(atomicNumber: number): string {
  if (
    atomicNumber === 1 ||
    atomicNumber === 6 ||
    atomicNumber === 7 ||
    atomicNumber === 8 ||
    atomicNumber === 15 ||
    atomicNumber === 16 ||
    atomicNumber === 34
  ) {
    return "Não-metal";
  }
  if ([3, 11, 19, 37, 55, 87].includes(atomicNumber)) {
    return "Metal alcalino";
  }
  if ([4, 12, 20, 38, 56, 88].includes(atomicNumber)) {
    return "Metal alcalinoterroso";
  }
  if ([5, 14, 32, 33, 51, 52].includes(atomicNumber)) {
    return "Semimetal";
  }
  if ([9, 17, 35, 53, 85, 117].includes(atomicNumber)) {
    return "Halogênio";
  }
  if ([2, 10, 18, 36, 54, 86, 118].includes(atomicNumber)) {
    return "Gás nobre";
  }
  if (atomicNumber >= 57 && atomicNumber <= 71) {
    return "Lantanídeo";
  }
  if (atomicNumber >= 89 && atomicNumber <= 103) {
    return "Actinídeo";
  }
  if (
    (atomicNumber >= 21 && atomicNumber <= 30) ||
    (atomicNumber >= 39 && atomicNumber <= 48) ||
    (atomicNumber >= 72 && atomicNumber <= 80) ||
    (atomicNumber >= 104 && atomicNumber <= 112)
  ) {
    return "Metal de transição";
  }
  return "Metal";
}

export const ELEMENTS: ElementItem[] = ELEMENT_ROWS.map(
  ([symbol, name, massNumber], index) => {
    const atomicNumber = index + 1;
    return {
      id: symbol.toLowerCase(),
      name,
      symbol,
      atomicNumber,
      massNumber,
      family: familyOf(atomicNumber),
      photo: "",
      photoOk: true,
      photoSource: null,
    };
  },
);
