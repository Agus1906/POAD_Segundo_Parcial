# Publicar el código del segundo parcial

La cuenta conectada a esta sesión no puede escribir en AlejandroPascolo/parcial-poad-dash. Un integrante con permisos debe realizar estos pasos.

1. Conservar una copia de este directorio y del PDF final.
2. En un checkout del repositorio con autenticación de escritura, crear una rama:
   `git switch -c parcial-2-analitica`
3. Copiar los archivos del ZIP al checkout, sin sobrescribir la carpeta .git ni subir .venv.
4. Revisar `git status` y el diff. Agregar backend/, assets/, models/, reports/, scripts/, app.py, entrenar.py, view/, data_processing.py, README.md, requirements*.txt, .gitignore y Abrir_Dashboard.cmd.
5. `git add .`
6. `git commit -m "Agregar backend estadistico y red neuronal al dashboard"`
7. `git push -u origin parcial-2-analitica`
8. Abrir y revisar el pull request en GitHub; integrar a main cuando corresponda.
9. Verificar en GitHub que backend/etl.py, entrenar.py y models/sector_mlp.joblib estén visibles públicamente.
10. Al publicar, actualizar la sección del PDF que señala que la publicación está pendiente. No presentar como publicado el código solo disponible localmente.
