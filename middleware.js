// Protection du site par identifiant et mot de passe (authentification HTTP « Basic »).
// Exécuté par Vercel (Routing Middleware) avant chaque page, image ou fichier du site.
// Identifiants : variables d'environnement Vercel SITE_USER et SITE_PASSWORD.
// Tant que SITE_PASSWORD n'est pas définie, le site reste en accès libre.

export default function middleware(request) {
  const user = process.env.SITE_USER || 'cv';
  const password = process.env.SITE_PASSWORD;
  if (!password) return; // aucun mot de passe configuré : accès libre

  const header = request.headers.get('authorization') || '';
  if (header.startsWith('Basic ')) {
    // Décodage en UTF-8 pour accepter les accents dans le mot de passe
    const decoded = Buffer.from(header.slice(6), 'base64').toString('utf8');
    const sep = decoded.indexOf(':');
    if (sep > 0 && decoded.slice(0, sep) === user && decoded.slice(sep + 1) === password) {
      return; // identifiants corrects : la page demandée s'affiche
    }
  }

  return new Response('Accès protégé : identifiant et mot de passe requis.', {
    status: 401,
    headers: {
      'WWW-Authenticate': 'Basic realm="WebCVOne", charset="UTF-8"',
      'Content-Type': 'text/plain; charset=utf-8',
      'Cache-Control': 'no-store',
    },
  });
}
