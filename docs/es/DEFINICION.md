# IACK: Definición canónica

> Traducción de docs/DEFINITION.md. Si hay diferencias, prevalece la versión en inglés.
>
> Versión original: [DEFINITION.md](../DEFINITION.md)

Esta página es la fuente única de verdad sobre qué es IACK. El README, la documentación, el sitio web (iack.ai) y cualquier gráfico deben coincidir con ella. Si no coinciden, prevalece esta página y el resto del material debe corregirse.

## Nombre

**IACK** significa **Integrity, Authenticity, Confidentiality, Key Management** (Integridad, Autenticidad, Confidencialidad, Gestión de claves): las cuatro propiedades de seguridad que evalúa el marco.

**Lema:** *Integrar · Analizar · Colaborar · Proteger.* El lema describe cómo se pretende usar IACK. No es una expansión de la sigla.

## Qué es IACK

IACK es un marco de código abierto para la **evaluación de seguridad basada en evidencias**. Quien evalúa describe un sistema como un conjunto de métricas. Cada métrica pertenece a un pilar y tiene:

- una puntuación entre 0 y 1;
- un peso;
- un umbral de aprobación;
- al menos una referencia de evidencia.

IACK valida esa entrada y la puntúa con una fórmula explícita y documentada. Produce resultados repetibles, interpretables y auditables.

## Los cuatro pilares

| Pilar | Pregunta que responde | Métricas de ejemplo |
|---|---|---|
| **Integrity** (Integridad) | ¿El sistema y sus datos están en el estado que deben estar? | Monitorización de integridad de archivos, deriva de configuración, cobertura del control de cambios |
| **Authenticity** (Autenticidad) | ¿Se puede confiar en que las identidades, las solicitudes y los artefactos proceden de donde dicen? | Cobertura de MFA, verificación de identidad de servicios, versiones firmadas |
| **Confidentiality** (Confidencialidad) | ¿Los datos sensibles solo están expuestos a quien debe verlos? | Cifrado en reposo y en tránsito, revisiones de acceso, clasificación de datos |
| **Key Management** (Gestión de claves) | ¿Las claves criptográficas se generan, almacenan, rotan y retiran con disciplina? | Antigüedad de la rotación de claves, cobertura de políticas de KMS, registro de acceso a claves |

Las evaluaciones también pueden incluir métricas de `governance` (gobernanza) y `asset_management` (gestión de activos), que dan soporte a los pilares. No son pilares en sí mismas.

## Qué hace IACK

- **Valida la entrada.** Comprueba que los campos obligatorios están presentes, que las puntuaciones, los pesos y los umbrales están dentro de [0, 1], que los pesos suman 1 y que cada métrica cita evidencia. La entrada que no supera la validación no se puntúa.
- **Puntúa con una fórmula explícita.** La puntuación global es la suma ponderada de las puntuaciones de las métricas. Una métrica aprueba cuando su puntuación es igual o superior a su umbral. La confianza depende del número de referencias de evidencia: alta con 3 o más, media con 2 y baja con 1.
- **Clasifica la ejecución.** La ejecución resulta en Passed (Aprobada), Review (Revisión) o Action Required (Acción requerida). Cada pilar se sitúa en una banda: good (buena), watch (vigilar) o action (acción).
- **Relaciona los resultados** con las funciones de NIST CSF 2.0 y con las técnicas de MITRE ATT&CK.
- **Evalúa la preparación post-cuántica** como parte de Key Management, a partir de un inventario criptográfico (ver más abajo).
- **Lleva un registro.** Guarda el historial de ejecuciones, los cambios de fórmula y los hashes SHA-256 de los resultados publicados, de modo que cualquier cambio en ellos es detectable.

## Preparación post-cuántica (Key Management)

`iack-pqc` convierte un inventario criptográfico en tres métricas de Key Management:

| Métrica | Puntuación |
|---|---|
| **KM-PQC-01** Cobertura del inventario criptográfico | Sistemas inventariados ÷ sistemas totales |
| **KM-PQC-02** Exposición a *harvest-now-decrypt-later* | 1 − (activos expuestos ÷ activos de clave pública que protegen la confidencialidad) |
| **KM-PQC-03** Progreso de la migración post-cuántica | Activos post-cuánticos o híbridos ÷ activos de clave pública |

- **La clasificación de algoritmos** sigue NIST FIPS 203, 204 y 205 (ML-KEM, ML-DSA, SLH-DSA), NIST SP 800-208 (LMS, XMSS) y NIST IR 8547. IR 8547 depreca los algoritmos de clave pública vulnerables a computación cuántica (RSA, DH, ECDH, DSA, ECDSA, EdDSA) después de 2030 y los prohíbe después de 2035.
- **No se consideran vulnerables a computación cuántica:** los algoritmos simétricos y los hashes (AES, ChaCha20, SHA-2, SHA-3, HMAC).
- **Los esquemas híbridos** (por ejemplo, X25519MLKEM768) cuentan como migrados. También `sntrup761x25519-sha512`, el híbrido de OpenSSH basado en Streamlined NTRU Prime, aunque NTRU Prime no sea un estándar de NIST. FrodoKEM y Classic McEliece, que están estandarizados en ISO/IEC 18033-2:2006/Amd 2:2026 pero no por NIST, también se reconocen como post-cuánticos.
- **Los algoritmos no reconocidos** se rechazan, no se adivinan.
- **La exposición** usa la desigualdad de Mosca. Un activo está expuesto cuando usa un algoritmo vulnerable a computación cuántica para el establecimiento de claves o el cifrado, y la vida útil de los datos más el tiempo de migración es mayor que los años hasta que exista un ordenador cuántico criptográficamente relevante (CRQC).
- **Las firmas** no están expuestas a *harvest-now-decrypt-later*, así que solo cuentan para el progreso de la migración.
- **El calendario del CRQC es una suposición que quien evalúa debe declarar, con su fuente.** IACK no lo predice, y un inventario sin fuente se rechaza.

Límites:

- Las métricas son tan precisas como el inventario.
- IACK no descubre la criptografía de los sistemas.
- No prueba las implementaciones.
- No verifica la evidencia citada para cada activo.

## Qué no hace IACK

- **No mide los sistemas por sí mismo.** Las puntuaciones son valores evaluados que aporta quien evalúa. IACK los agrega y los comprueba.
- **No verifica la evidencia.** Exige que cada métrica cite evidencia, pero no confirma que la evidencia exista ni que sea correcta.
- **No hace que los resultados sean verdaderos.** Los resultados son tan precisos como los valores evaluados y la evidencia que los respalda. IACK los hace transparentes y comprobables.
- **No correlaciona eventos, no detecta amenazas y no usa IA.**

## Líneas de investigación (no implementadas)

Estas ideas están en estudio. No deben presentarse como capacidades actuales.

- **Previsión y detección de anomalías asistidas por IA.**
- **Mapeo a MITRE D3FEND.**

## Borradores anteriores

Los primeros borradores de IACK describían un modelo distinto, con un pilar de Disponibilidad, un proxy de confidencialidad I(t) × A(t) y una medición en tiempo real «quantum-safe» y «AI-driven». Ese modelo nunca se implementó. Esta definición lo sustituye.
