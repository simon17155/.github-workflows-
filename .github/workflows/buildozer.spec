# (str) Title of your application
title = digNews202608

# (str) Package name
package.name = dignews202608

# (str) Package domain (needed for android packaging)
package.domain = org.dignews

# (list) Source files to include (let it include python files)
source.include_exts = py,png,jpg,kv,atlas

# (list) Application requirements
# 必須包含 requests 網路請求套件以及 sqlite3 相關支援
requirements = python3,kivy,requests,urllib3,idna,certifi,charset-normalizer

# (str) Supported orientations
orientation = portrait

# (list) Permissions
android.permissions = INTERNET
