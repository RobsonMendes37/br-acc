export interface BrazilStateMeta {
  codarea: string;
  uf: string;
  name: string;
  region: "Norte" | "Nordeste" | "Centro-Oeste" | "Sudeste" | "Sul";
  capital: string;
  center: [number, number];
  zoom: number;
}

export const BRAZIL_STATES_META: BrazilStateMeta[] = [
  { codarea: "11", uf: "RO", name: "Rondônia", region: "Norte", capital: "Porto Velho", center: [-10.83, -63.34], zoom: 7 },
  { codarea: "12", uf: "AC", name: "Acre", region: "Norte", capital: "Rio Branco", center: [-9.02, -70.81], zoom: 7 },
  { codarea: "13", uf: "AM", name: "Amazonas", region: "Norte", capital: "Manaus", center: [-3.47, -65.1], zoom: 6 },
  { codarea: "14", uf: "RR", name: "Roraima", region: "Norte", capital: "Boa Vista", center: [1.99, -61.33], zoom: 7 },
  { codarea: "15", uf: "PA", name: "Pará", region: "Norte", capital: "Belém", center: [-3.79, -52.48], zoom: 6 },
  { codarea: "16", uf: "AP", name: "Amapá", region: "Norte", capital: "Macapá", center: [1.41, -51.77], zoom: 7 },
  { codarea: "17", uf: "TO", name: "Tocantins", region: "Norte", capital: "Palmas", center: [-10.18, -48.33], zoom: 7 },
  { codarea: "21", uf: "MA", name: "Maranhão", region: "Nordeste", capital: "São Luís", center: [-4.96, -45.27], zoom: 7 },
  { codarea: "22", uf: "PI", name: "Piauí", region: "Nordeste", capital: "Teresina", center: [-7.72, -42.73], zoom: 7 },
  { codarea: "23", uf: "CE", name: "Ceará", region: "Nordeste", capital: "Fortaleza", center: [-5.2, -39.53], zoom: 7 },
  { codarea: "24", uf: "RN", name: "Rio Grande do Norte", region: "Nordeste", capital: "Natal", center: [-5.81, -36.59], zoom: 8 },
  { codarea: "25", uf: "PB", name: "Paraíba", region: "Nordeste", capital: "João Pessoa", center: [-7.12, -36.72], zoom: 8 },
  { codarea: "26", uf: "PE", name: "Pernambuco", region: "Nordeste", capital: "Recife", center: [-8.38, -37.86], zoom: 7 },
  { codarea: "27", uf: "AL", name: "Alagoas", region: "Nordeste", capital: "Maceió", center: [-9.62, -36.82], zoom: 8 },
  { codarea: "28", uf: "SE", name: "Sergipe", region: "Nordeste", capital: "Aracaju", center: [-10.57, -37.45], zoom: 8 },
  { codarea: "29", uf: "BA", name: "Bahia", region: "Nordeste", capital: "Salvador", center: [-12.58, -41.7], zoom: 6 },
  { codarea: "31", uf: "MG", name: "Minas Gerais", region: "Sudeste", capital: "Belo Horizonte", center: [-18.51, -44.55], zoom: 6 },
  { codarea: "32", uf: "ES", name: "Espírito Santo", region: "Sudeste", capital: "Vitória", center: [-19.18, -40.31], zoom: 8 },
  { codarea: "33", uf: "RJ", name: "Rio de Janeiro", region: "Sudeste", capital: "Rio de Janeiro", center: [-22.35, -42.66], zoom: 8 },
  { codarea: "35", uf: "SP", name: "São Paulo", region: "Sudeste", capital: "São Paulo", center: [-22.29, -48.62], zoom: 7 },
  { codarea: "41", uf: "PR", name: "Paraná", region: "Sul", capital: "Curitiba", center: [-24.89, -51.55], zoom: 7 },
  { codarea: "42", uf: "SC", name: "Santa Catarina", region: "Sul", capital: "Florianópolis", center: [-27.24, -50.22], zoom: 7 },
  { codarea: "43", uf: "RS", name: "Rio Grande do Sul", region: "Sul", capital: "Porto Alegre", center: [-29.75, -53.31], zoom: 7 },
  { codarea: "50", uf: "MS", name: "Mato Grosso do Sul", region: "Centro-Oeste", capital: "Campo Grande", center: [-20.77, -54.79], zoom: 7 },
  { codarea: "51", uf: "MT", name: "Mato Grosso", region: "Centro-Oeste", capital: "Cuiabá", center: [-12.68, -55.92], zoom: 6 },
  { codarea: "52", uf: "GO", name: "Goiás", region: "Centro-Oeste", capital: "Goiânia", center: [-15.83, -49.84], zoom: 7 },
  { codarea: "53", uf: "DF", name: "Distrito Federal", region: "Centro-Oeste", capital: "Brasília", center: [-15.79, -47.88], zoom: 10 },
];

export const BRAZIL_UF_BY_CODE: Record<string, BrazilStateMeta> = Object.fromEntries(
  BRAZIL_STATES_META.map((s) => [s.codarea, s]),
);

export const BRAZIL_UF_BY_SIGLA: Record<string, BrazilStateMeta> = Object.fromEntries(
  BRAZIL_STATES_META.map((s) => [s.uf, s]),
);

const normalizeCityKey = (name: string, uf: string) =>
  `${name.trim().toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "")}/${uf.trim().toUpperCase()}`;

export const CITY_COORDS: Record<string, [number, number]> = {
  // Capitais
  "porto velho/RO": [-8.76, -63.9],
  "rio branco/AC": [-9.97, -67.81],
  "manaus/AM": [-3.12, -60.02],
  "boa vista/RR": [2.82, -60.67],
  "belem/PA": [-1.46, -48.5],
  "macapa/AP": [0.03, -51.07],
  "palmas/TO": [-10.18, -48.33],
  "sao luis/MA": [-2.53, -44.3],
  "teresina/PI": [-5.09, -42.8],
  "fortaleza/CE": [-3.72, -38.54],
  "natal/RN": [-5.79, -35.21],
  "joao pessoa/PB": [-7.12, -34.86],
  "recife/PE": [-8.05, -34.88],
  "maceio/AL": [-9.67, -35.74],
  "aracaju/SE": [-10.91, -37.07],
  "salvador/BA": [-12.97, -38.51],
  "belo horizonte/MG": [-19.92, -43.94],
  "vitoria/ES": [-20.32, -40.34],
  "rio de janeiro/RJ": [-22.91, -43.17],
  "sao paulo/SP": [-23.55, -46.63],
  "curitiba/PR": [-25.43, -49.27],
  "florianopolis/SC": [-27.6, -48.55],
  "porto alegre/RS": [-30.03, -51.23],
  "campo grande/MS": [-20.44, -54.65],
  "cuiaba/MT": [-15.6, -56.1],
  "goiania/GO": [-16.68, -49.26],
  "brasilia/DF": [-15.79, -47.88],
  "orgao federal/DF": [-15.79, -47.88],
  // Polos municipais frequentes no PNCP
  "rio claro/SP": [-22.41, -47.56],
  "araras/SP": [-22.36, -47.38],
  "campinas/SP": [-22.91, -47.06],
  "sorocaba/SP": [-23.5, -47.46],
  "santos/SP": [-23.96, -46.33],
  "ribeirao preto/SP": [-21.17, -47.81],
  "sao jose dos campos/SP": [-23.18, -45.88],
  "guarulhos/SP": [-23.45, -46.53],
  "niteroi/RJ": [-22.88, -43.1],
  "duque de caxias/RJ": [-22.79, -43.31],
  "uberlandia/MG": [-18.92, -48.28],
  "contagem/MG": [-19.93, -44.05],
  "juiz de fora/MG": [-21.76, -43.35],
  "londrina/PR": [-23.31, -51.16],
  "maringa/PR": [-23.42, -51.94],
  "joinville/SC": [-26.3, -48.85],
  "blumenau/SC": [-26.92, -49.07],
  "caxias do sul/RS": [-29.17, -51.18],
  "pelotas/RS": [-31.77, -52.34],
  "feira de santana/BA": [-12.27, -38.97],
  "campina grande/PB": [-7.23, -35.88],
  "caruaru/PE": [-8.28, -35.98],
  "anapolis/GO": [-16.33, -48.95],
  "dourados/MS": [-22.22, -54.81],
  "santarem/PA": [-2.44, -54.71],
  "imperatriz/MA": [-5.53, -47.49],
};

export function resolveCityCoordinates(municipality: string, uf: string, index = 0): [number, number] {
  const key = normalizeCityKey(municipality, uf);
  if (CITY_COORDS[key]) return CITY_COORDS[key]!;

  const meta = BRAZIL_UF_BY_SIGLA[uf.trim().toUpperCase()];
  if (!meta) return [-15.79 + (index % 3) * 0.4, -47.88 + (index % 3) * 0.4];

  // Distribuição determinística em torno do centro real do estado sem sobrepor pontos
  const angle = ((index * 137.5) * Math.PI) / 180;
  const dist = 0.25 + (index % 4) * 0.18;
  return [
    Number((meta.center[0] + Math.sin(angle) * dist).toFixed(4)),
    Number((meta.center[1] + Math.cos(angle) * dist).toFixed(4)),
  ];
}

let cachedBrazilGeo: GeoJSON.GeoJsonObject | null = null;
const cachedStateMunGeo = new Map<string, GeoJSON.GeoJsonObject>();

export async function fetchBrazilStatesGeoJson(): Promise<GeoJSON.GeoJsonObject> {
  if (cachedBrazilGeo) return cachedBrazilGeo;
  try {
    const localRes = await fetch("/geo/brazil-ufs.geojson");
    if (localRes.ok) {
      cachedBrazilGeo = (await localRes.json()) as GeoJSON.GeoJsonObject;
      return cachedBrazilGeo;
    }
  } catch {
    /* fallback to IBGE public API when local static asset is unavailable */
  }
  const res = await fetch(
    "https://servicodados.ibge.gov.br/api/v3/malhas/paises/BR?intrarregiao=UF&qualidade=minima&formato=application/vnd.geo+json",
  );
  if (!res.ok) throw new Error(`IBGE UF status ${res.status}`);
  cachedBrazilGeo = (await res.json()) as GeoJSON.GeoJsonObject;
  return cachedBrazilGeo;
}

export async function fetchStateMunicipalitiesGeoJson(uf: string): Promise<GeoJSON.GeoJsonObject | null> {
  const meta = BRAZIL_UF_BY_SIGLA[uf.trim().toUpperCase()];
  if (!meta) return null;
  if (cachedStateMunGeo.has(meta.uf)) return cachedStateMunGeo.get(meta.uf)!;

  const res = await fetch(
    `https://servicodados.ibge.gov.br/api/v3/malhas/estados/${meta.codarea}?intrarregiao=municipio&qualidade=minima&formato=application/vnd.geo+json`,
  );
  if (!res.ok) return null;
  const json = (await res.json()) as GeoJSON.GeoJsonObject;
  cachedStateMunGeo.set(meta.uf, json);
  return json;
}
