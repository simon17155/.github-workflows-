val python = Python.getInstance()
val pyModule = python.getModule("dig_backend")

// Pass inputs from Android UI checkboxes to your Python function
val contextPath = applicationContext.filesDir.absolutePath
val result = pyModule.callAttr("search_crossref_references", topic, 20, languagesList, regionsList, contextPath)
