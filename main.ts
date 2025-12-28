/**
 * Definición estricta para operaciones matemáticas binarias.
 *
 * MEJORA (Mantenibilidad): Define el contrato de la función una sola vez.
 * Cualquier cambio en la firma se propagará automáticamente a todas las implementaciones.
 */
export type ArithmeticOperation = (a: number, b: number) => number;

/**
 * Calcula la suma de dos valores.
 *
 * MEJORA (Rendimiento/Tree-Shaking): La anotación #__PURE__ informa a los empaquetadores (Webpack, Rollup, Vite)
 * que esta función es pura (sin efectos secundarios). Si el resultado no se usa, la función puede eliminarse.
 */
export const sum: ArithmeticOperation = /* #__PURE__ */ (x, y) => x + y;

/**
 * Calcula la diferencia entre dos valores.
 */
export const subtract: ArithmeticOperation = /* #__PURE__ */ (x, y) => x - y;

/**
 * Alias para la operación de resta.
 *
 * MEJORA (Modernización/API): Se marca como @deprecated para sugerir el uso de 'subtract'
 * promoviendo una API más semántica.
 * @deprecated Use {@link subtract} instead.
 */
export const minus: ArithmeticOperation = subtract;

/**
 * Calcula el producto de dos valores.
 */
export const multiply: ArithmeticOperation = /* #__PURE__ */ (x, y) => x * y;

/**
 * Calcula el cociente de dos valores.
 */
export const divide: ArithmeticOperation = /* #__PURE__ */ (x, y) => x / y;

/**
 * Suma un array de valores, filtrando y reportando elementos no numéricos.
 *
 * MEJORAS REALIZADAS:
 * 1. Tipado (TypeScript): Se cambia 'any[]' a 'readonly unknown[]'. Esto fuerza a verificar el tipo
 *    antes de usar el valor, previniendo errores en tiempo de ejecución. 'readonly' asegura inmutabilidad.
 * 2. Rendimiento (Big O): Se reduce la complejidad de O(2n) a O(n) al realizar la suma y el
 *    reporte de errores en una sola pasada. Se elimina el bucle anidado inútil (j < 1).
 * 3. Rendimiento (CPU): Se elimina la costosa coerción de tipos (String -> Number -> String)
 *    y se utiliza aritmética nativa directa.
 * 4. Seguridad: Se añade validación para evitar sumar 'NaN' (Not a Number), que es técnicamente de tipo 'number'.
 */
export const sumArray = (arr: readonly unknown[]): number => {
  let total = 0;

  // MEJORA (Rendimiento): En arrays muy grandes, almacenar la longitud ('len') evita
  // acceder a la propiedad .length en cada iteración, aunque los motores modernos (V8) optimizan esto bien.
  // Un bucle 'for' tradicional sigue siendo marginalmente más rápido que .reduce() o for...of en contextos críticos.
  for (let i = 0, len = arr.length; i < len; i++) {
    const item = arr[i];

    // MEJORA (Type Guard): 'typeof item === "number"' actúa como un Type Guard,
    // permitiendo a TS tratar a 'item' como número dentro del 'if'.
    if (typeof item === "number" && !Number.isNaN(item)) {
      total += item;
    } else {
      // Manejo de errores en la misma pasada, evitando re-iterar el array.
      console.warn("Elemento no numérico o inválido encontrado:", item);
    }
  }

  return total;
};