# Guide de Contribution

Merci de votre intérêt pour contribuer à Bible Méditation RAG ! Ce guide vous aidera à bien démarrer.

## Code de Conduite

En participant à ce projet, vous acceptez de respecter notre code de conduite :
- Être respectueux et inclusif
- Accepter les critiques constructives
- Se concentrer sur ce qui est meilleur pour la communauté
- Faire preuve d'empathie envers les autres membres

## Comment Contribuer

### Signaler des Bugs

1. Vérifiez que le bug n'a pas déjà été signalé dans les Issues
2. Créez une nouvelle Issue avec le template "Bug Report"
3. Incluez :
   - Description claire du problème
   - Étapes pour reproduire
   - Comportement attendu vs observé
   - Environnement (OS, versions, etc.)
   - Screenshots si pertinent

### Proposer des Fonctionnalités

1. Vérifiez que la fonctionnalité n'est pas déjà proposée
2. Créez une Issue avec le template "Feature Request"
3. Décrivez :
   - Le problème que ça résout
   - La solution proposée
   - Les alternatives considérées
   - Impact sur l'existant

### Soumettre des Pull Requests

1. **Fork le projet**
   ```bash
   git clone https://github.com/votre-username/medidation-bible-app
   cd medidation-bible-app
   ```

2. **Créer une branche**
   ```bash
   git checkout -b feature/ma-fonctionnalite
   # ou
   git checkout -b fix/mon-bug
   ```

3. **Développer**
   - Suivez les conventions de code
   - Ajoutez des tests
   - Mettez à jour la documentation
   - Commit avec des messages clairs

4. **Tester localement**
   ```bash
   # Backend
   cd backend
   pytest

   # Frontend
   cd frontend
   npm run lint
   npm run build
   ```

5. **Push et créer la PR**
   ```bash
   git push origin feature/ma-fonctionnalite
   ```
   Puis créez la PR sur GitHub avec une description détaillée

## Standards de Code

### Python (Backend)

- Style : PEP 8
- Formatter : Black (line-length=120)
- Imports : isort
- Type hints : Oui (mypy)
- Docstrings : Google style

Exemple :
```python
def my_function(param1: str, param2: int) -> bool:
    """
    Description courte de la fonction.

    Args:
        param1: Description du paramètre 1
        param2: Description du paramètre 2

    Returns:
        Description du retour

    Raises:
        ValueError: Quand param2 est négatif
    """
    pass
```

### TypeScript (Frontend)

- Style : Airbnb / Prettier
- Composants : Function components + hooks
- Types : Pas de `any` sauf justifié
- Props : Interfaces explicites

Exemple :
```typescript
interface MyComponentProps {
  title: string
  onSubmit: (value: string) => void
}

export default function MyComponent({ title, onSubmit }: MyComponentProps) {
  // ...
}
```

## Tests

### Backend

```bash
cd backend
pytest                                    # Tous les tests
pytest tests/test_llm_adapters.py        # Tests spécifiques
pytest --cov=app --cov-report=html       # Avec coverage
```

### Frontend

```bash
cd frontend
npm test                                  # Tests unitaires
npm run test:e2e                         # Tests E2E (si configuré)
```

## Structure des Commits

Format : `<type>(<scope>): <description>`

Types :
- `feat`: Nouvelle fonctionnalité
- `fix`: Correction de bug
- `docs`: Documentation
- `style`: Formatage, style
- `refactor`: Refactoring
- `test`: Ajout de tests
- `chore`: Maintenance, config

Exemples :
```
feat(backend): ajouter support OpenRouter
fix(frontend): corriger affichage sources
docs(readme): mettre à jour guide installation
test(rag): ajouter tests pour service RAG
```

## Documentation

- README.md : Guide utilisateur
- docs/architecture.md : Architecture technique
- Docstrings : Dans le code
- API : OpenAPI/Swagger auto-généré

## Processus de Review

1. Automated checks doivent passer (CI)
2. Au moins 1 review d'un maintainer
3. Pas de conflits avec main
4. Tests et documentation à jour

## Premiers Pas

Bonnes premières contributions :
- Corriger des typos dans la documentation
- Ajouter des tests
- Améliorer les messages d'erreur
- Traduire la documentation

Issues taggées `good-first-issue` sont idéales pour débuter !

## Questions ?

- Ouvrez une Discussion sur GitHub
- Rejoignez notre Discord
- Contactez les maintainers

Merci pour votre contribution ! 🙏
