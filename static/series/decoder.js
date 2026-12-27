/* Identification prudente des Opel GT 1968–1973. Aucune requête réseau. */
(function (root, factory) {
  'use strict';
  const api = factory();
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.OpelGTSerials = api;
})(typeof globalThis !== 'undefined' ? globalThis : this, function () {
  'use strict';
  const text = value => String(value || '').normalize('NFKC').toUpperCase().trim();
  const compact = value => text(value).replace(/[\s.*\-–—/]/g, '');
  const unique = values => [...new Set(values.filter(Boolean))];

  function readChassis(value, reference) {
    const raw = compact(value);
    let number = raw;
    let note = '';
    if (/^[0O]Y[0O]7NC\d{7}$/.test(number)) {
      number = '0Y07NC' + number.slice(6);
      if (number !== raw) note = 'Préfixe américain : les lettres O du préfixe ont été interprétées comme des zéros. Vérifiez la frappe originale.';
      return {number, prefix: '0Y07NC', sequence: number.slice(6), model: reference.models.us1973, note};
    }
    if (/^\d{9}$/.test(number) && reference.models[number.slice(0, 2)]) {
      return {number, prefix: number.slice(0, 2), sequence: number.slice(2), model: reference.models[number.slice(0, 2)], note};
    }
    return {number, error: number.length === 17
      ? 'Le format VIN moderne de 17 caractères ne correspond pas au référentiel des GT 1968–1973.'
      : 'Numéro non reconnu : recopiez le préfixe et les sept chiffres, ou le numéro américain complet à treize caractères. Aucun modèle ne sera deviné.'};
  }

  function readEngine(value, reference) {
    const number = compact(value);
    const match = number.match(/^(11SR|19US|19S)(\d{0,10})$/);
    if (!match) return {number, error: /^\d+$/.test(number)
      ? 'Le numéro moteur sans son préfixe (11SR, 19S ou 19US) ne permet pas de reconnaître le type.'
      : 'Type moteur absent du référentiel : aucune cylindrée ni provenance ne peut être attribuée avec fiabilité.'};
    return {number, prefix: match[1], sequence: match[2], model: reference.engines[match[1]]};
  }

  function readPlate(value) {
    const plate = text(value);
    const vins = [...plate.matchAll(/(?:^|[^A-Z0-9])((?:(?:93|94|77|79)(?:[\s.-]*\d){7}|[0O]Y[0O]7NC(?:[\s.-]*\d){7}))(?![A-Z0-9])/g)].map(match => match[1]);
    const engines = [...plate.matchAll(/\b(?:MOTOR|MOTEUR|ENGINE|MOT\.?)[\s:./A-Z-]{0,16}?((?:11SR|19US|19S)[\s*-]*\d{1,10})\b/g)].map(match => match[1]);
    const paint = [], trim = [], notes = [];
    for (const line of plate.split(/[\n;]+/)) {
      const hasPaint = /\b(?:FARBE|PAINT|COLOU?R|COULEUR|PEINTURE|LACK)\b/.test(line);
      const hasTrim = /\b(?:POLSTER|TRIM|UPHOLSTERY|SELLERIE|INTERIEUR|INTÉRIEUR|AUSSTATTUNG)\b/.test(line);
      const codes = [...line.matchAll(/\b\d{3}\b/g)].map(match => match[0]);
      const legacyPaint = line.match(/\b(?:FARBE|PAINT|COLOU?R|COULEUR|PEINTURE|LACK)\b(?:[\s/:-]+(?:COLOU?R|FARBE|ENAMEL|LACK))*[\s:=/-]+([A-Z]{2}|\d{2})(?=\s|$)/);
      if (hasPaint && hasTrim) {
        const p = line.match(/\b(?:FARBE|PAINT|COLOU?R|COULEUR|PEINTURE|LACK)\s*[:=/-]?\s*(\d{3}|[A-Z]{2}|\d{2})\b/);
        const t = line.match(/\b(?:POLSTER|TRIM|UPHOLSTERY|SELLERIE|INTERIEUR|INTÉRIEUR|AUSSTATTUNG)\s*[:=/-]?\s*(\d{3})\b/);
        if (p) paint.push(p[1]);
        if (t) trim.push(t[1]);
        if (!p || !t) notes.push('Libellés peinture/sellerie ambigus sur la plaque : utilisez les deux champs de codes séparés.');
      } else if (hasPaint && legacyPaint && codes.length <= 1) {
        paint.push(legacyPaint[1]);
        if (codes.length) {
          trim.push(codes[0]);
          notes.push('Code peinture ancien suivi du code sellerie : vérifiez cet ordre sur votre plaque.');
        }
      } else if (hasPaint && codes.length === 2) {
        paint.push(codes[0]); trim.push(codes[1]);
        notes.push('Ligne FARBE / COLOUR à deux codes : lecture peinture puis sellerie. Vérifiez cet ordre sur votre plaque.');
      } else if (hasPaint && codes.length === 1) paint.push(codes[0]);
      else if (hasTrim && codes.length === 1) trim.push(codes[0]);
      else if ((hasPaint || hasTrim) && codes.length > 1) notes.push('Plusieurs codes sans attribution certaine : précisez la peinture et la sellerie dans les champs séparés.');
    }
    const type = plate.match(/\bGT[\s-]*A[\s-]*L\b|\bGT[\s/-]*J\b|\bGT[\s-]*A\b/);
    return {vins: unique(vins), engines: unique(engines), paint: unique(paint), trim: unique(trim), type: type ? type[0] : '', notes};
  }

  function sameVehicle(left, right) {
    if (left.number === right.number) return true;
    return left.sequence === right.sequence && [left.prefix, right.prefix].includes('0Y07NC')
      && [left.prefix, right.prefix].includes('77');
  }

  function analyse(input, reference) {
    const names = ['chassis', 'engine', 'plate', 'paint', 'trim'];
    const values = Object.fromEntries(names.map(name => [name, String(input[name] || '').trim()]));
    const result = {errors: [], warnings: [], groups: [], sources: [], identified: false};
    if (names.some(name => values[name].length > (name === 'plate' ? 1600 : 80))) {
      result.errors.push('Saisie trop longue : 80 caractères par numéro ou code, 1 600 pour les inscriptions de la plaque.');
      return result;
    }
    if (!values.chassis && !values.engine && !values.plate && !values.paint && !values.trim) {
      result.errors.push('Saisissez au moins un numéro de châssis, de moteur ou une inscription de la plaque constructeur.');
      return result;
    }
    const groups = {};
    const add = (group, label, value, status, sources = []) => {
      if (!groups[group]) { groups[group] = {title: group, fields: []}; result.groups.push(groups[group]); }
      groups[group].fields.push({label, value, status, sources});
      result.sources.push(...sources);
    };
    const plate = readPlate(values.plate);
    result.warnings.push(...plate.notes);
    let chassis = null;
    const chassisReadings = unique([values.chassis, ...plate.vins]).map(value => readChassis(value, reference));
    for (const reading of chassisReadings) {
      if (reading.error) result.warnings.push(reading.error);
      if (reading.note) result.warnings.push(reading.note);
    }
    const validChassis = chassisReadings.filter(reading => reading.model);
    const conflict = validChassis.some(reading => !sameVehicle(reading, validChassis[0]));
    if (conflict) {
      add('Châssis et véhicule', 'Numéros incompatibles', validChassis.map(item => item.number).join(' / '), 'conflict');
      result.warnings.push('Le châssis saisi et celui de la plaque ne concordent pas. Le modèle et le millésime ne sont pas attribués. Vérifiez les frappes et les documents.');
    } else if (validChassis.length) chassis = validChassis[0];
    if (chassis) {
      result.identified = true;
      add('Châssis et véhicule', 'Numéro lu', chassis.number, 'transcribed');
      add('Châssis et véhicule', 'Famille indiquée par le préfixe', chassis.model.name, 'documented', chassis.model.sources);
      add('Châssis et véhicule', 'Motorisation prévue pour cette famille', chassis.model.engine, 'documented', chassis.model.sources);
      add('Châssis et véhicule', 'Destination indiquée par le type', chassis.model.market, chassis.prefix === '93' || chassis.prefix === '94' ? 'unavailable' : 'documented', chassis.model.sources);
      add('Châssis et véhicule', 'Suite numérique', chassis.sequence + ' — ce rang ne représente pas le nombre de GT fabriquées.', 'transcribed', ['ogts']);
      const seq = Number(chassis.sequence);
      if (chassis.prefix === '0Y07NC') {
        add('Châssis et véhicule', 'Millésime indiqué par ce format', '1973, présentation américaine à treize caractères. Ne donne pas la date exacte de fabrication.', 'documented', ['ogts', 'manual1973']);
      } else if (['94', '77'].includes(chassis.prefix)) {
        let year = '';
        if (chassis.prefix === '94' && seq >= 1535504 && seq < 1888188) year = '1969';
        if (chassis.prefix === '94' && seq >= 1888188 && seq < 1888818) year = '1969 ou 1970 : seuil de transition différent selon les références (1 888 188 / 1 888 818).';
        if (chassis.prefix === '94' && seq >= 1888818 && seq < 2265862) year = '1970';
        if (chassis.prefix === '77' && seq >= 2265862 && seq < 2560567) year = '1971';
        if (chassis.prefix === '77' && seq >= 2560567 && seq < 2944586) year = '1972';
        if (chassis.prefix === '77' && seq >= 2944586) year = '1973';
        add('Châssis et véhicule', 'Repère de millésime', year ? year + ' — estimation issue des seuils publiés ; le millésime peut commencer l’année civile précédente.' : 'Séquence hors des intervalles documentés pour ce préfixe.', year ? 'estimated' : 'unavailable', ['ogts', 'opelparts']);
      } else {
        add('Châssis et véhicule', 'Millésime individuel', 'Non déterminé par les seuls seuils disponibles pour ce type. Consulter les documents ou archives.', 'unavailable');
      }
    } else if (values.chassis || plate.vins.length) {
      if (!conflict) add('Châssis et véhicule', 'Identification', 'Aucun châssis GT reconnu avec certitude.', 'unavailable');
    }

    const engineReadings = unique([values.engine, ...plate.engines]).map(value => readEngine(value, reference));
    for (const reading of engineReadings) if (reading.error) result.warnings.push(reading.error);
    const engines = engineReadings.filter(reading => reading.model);
    let engine = engines.find(reading => reading.sequence) || engines[0];
    if (engines.some(reading => reading.prefix !== engine.prefix || (reading.sequence && engine.sequence && reading.sequence !== engine.sequence))) {
      add('Moteur', 'Numéros moteur incompatibles', engines.map(item => item.number).join(' / '), 'conflict');
      result.warnings.push('Les lectures moteur diffèrent : vérifiez les inscriptions avant de les rapprocher du véhicule.');
      engine = null;
    }
    if (engine) {
      result.identified = true;
      add('Moteur', 'Numéro lu', engine.number, 'transcribed');
      add('Moteur', 'Type moteur', engine.model.name, 'documented', engine.model.sources);
      add('Moteur', 'Cylindrée', engine.model.capacity, 'documented', engine.model.sources);
      add('Moteur', 'Architecture', engine.model.layout, 'documented', engine.model.sources);
      add('Moteur', 'Numéro de série du moteur', engine.sequence || 'Absent : seul le type a été saisi.', engine.sequence ? 'transcribed' : 'unavailable');
      add('Moteur', 'Provenance du bloc', 'Ce type a aussi été utilisé sur d’autres Opel. Il ne prouve pas une provenance GT ni le montage d’origine sur ce véhicule.', 'unavailable', engine.model.sources);
      if (chassis) {
        const compatible = chassis.model.family === engine.model.family;
        add('Moteur', 'Rapprochement châssis / moteur', compatible
          ? 'Familles de cylindrée cohérentes. Cela ne démontre pas que le moteur est celui monté en usine.'
          : 'Cylindrées différentes de la famille prévue : moteur remplacé ou erreur de lecture possible.', compatible ? 'documented' : 'conflict', ['ogts']);
        if (!compatible) result.warnings.push('Le type moteur ne correspond pas à la famille indiquée par le châssis.');
      }
    } else if (values.engine) add('Moteur', 'Identification du moteur', 'Aucun type moteur reconnu avec certitude.', 'unavailable');

    let trimCode = '';
    for (const kind of ['paint', 'trim']) {
      const codes = unique([compact(values[kind]), ...plate[kind]]);
      const label = kind === 'paint' ? 'Peinture indiquée par la plaque' : 'Sellerie indiquée par la plaque';
      if (codes.length > 1) {
        add('Couleurs et finition', label, 'Codes contradictoires : ' + codes.join(' / ') + '. Aucune couleur retenue.', 'conflict');
        result.warnings.push('Les codes de ' + (kind === 'paint' ? 'peinture' : 'sellerie') + ' saisis séparément et sur la plaque diffèrent.');
      } else if (codes.length === 1) {
        const code = codes[0];
        const entry = reference[kind][code];
        if (kind === 'trim' && entry) trimCode = code;
        if (entry) {
          add('Couleurs et finition', label, code + ' — ' + entry.name, entry.status, entry.sources);
          result.identified = true;
        } else if (kind === 'paint' && reference.legacy_paint[code]) {
          add('Couleurs et finition', label, code + ' — correspondance(s) publiée(s) : ' + reference.legacy_paint[code] + '. Lecture à confirmer selon marché et millésime ; préférez le code Opel à trois chiffres.', 'estimated', ['ogtspaint']);
        } else add('Couleurs et finition', label, code + ' — code absent du référentiel ; aucune couleur attribuée.', 'unavailable');
      } else add('Couleurs et finition', label, 'Code non fourni ou non attribuable. Impossible à déduire du numéro de châssis ou de moteur.', 'unavailable');
    }
    if (plate.type) add('Couleurs et finition', 'Type recopié sur la plaque', plate.type + ' — inscription déclarée, sans contrôle d’authenticité.', 'transcribed');
    if (chassis && chassis.model.family === '1100' && /^GT[\s/-]*J$/.test(plate.type)) {
      add('Couleurs et finition', 'Variante déclarée sur la plaque', 'La mention GT/J et le châssis de famille 1100 ne concordent pas. Vérifiez les inscriptions et documents.', 'conflict', ['ogts', 'fia1900']);
    }
    if (chassis && chassis.prefix === '79') {
      add('Couleurs et finition', 'Variante GT/J', trimCode === '451'
        ? 'Type 79 et sellerie 451 : combinaison compatible avec une GT/J. À confirmer par les documents et l’équipement d’origine.'
        : 'Le préfixe 79 seul ne distingue pas une GT/J d’une GT/AL. Une plaque GT-AL n’exclut pas une GT/J.', trimCode === '451' ? 'estimated' : 'unavailable', ['fia1900', 'trimresearch']);
    }
    if (values.plate && !plate.vins.length && !plate.engines.length && !plate.paint.length && !plate.trim.length && !plate.type) {
      result.warnings.push('Aucune inscription attribuable sur cette plaque. Recopiez les lignes complètes avec leurs libellés, ou utilisez les champs séparés. Un numéro de plaque isolé ne donne pas les couleurs.');
    }
    add('Ce qui nécessite une confirmation', 'Couleurs réellement montées en usine', 'Le décodage décrit les codes recopiés. Une plaque remplacée, une erreur de transcription ou une restauration peut différer des archives de fabrication.', 'unavailable', ['archives']);
    add('Ce qui nécessite une confirmation', 'Date exacte, moteur d’origine et options', 'Non déductibles de ces seuls numéros. Le rapprochement des derniers chiffres ne prouve pas un moteur « matching numbers ». Les archives Opel peuvent fournir des renseignements selon les dossiers conservés.', 'unavailable', ['archives']);
    add('Ce qui nécessite une confirmation', 'Phase 1 / phase 2', 'Pas de phase globale attribuée : les organes ont évolué à des dates différentes et peuvent avoir été remplacés.', 'unavailable');
    result.warnings = unique(result.warnings);
    result.sources = unique(result.sources);
    return result;
  }
  return {analyse, readChassis, readEngine, readPlate};
});
