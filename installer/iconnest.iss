; IconNest per-user installer (no admin). Build: ISCC.exe installer\iconnest.iss
#define MyAppName "IconNest"
#define MyAppVersion "1.2.1"
#define MyAppPublisher "sovit79"
#define MyAppExeName "IconNest.exe"

[Setup]
AppId={{B8FA91FF-6A53-44A7-8EA7-B42EE15790AC}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={localappdata}\Programs\{#MyAppName}
DisableProgramGroupPage=yes
LicenseFile=..\LICENSE
OutputDir=..\build
OutputBaseFilename={#MyAppName}-Setup-{#MyAppVersion}
SetupIconFile=..\assets\icon.ico
UninstallDisplayIcon={app}\{#MyAppExeName}
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
Compression=lzma2/max
SolidCompression=yes
DefaultGroupName={#MyAppName}
WizardStyle=modern
LanguageDetectionMethod=uilanguage
ShowLanguageDialog=yes

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"
Name: "arabic"; MessagesFile: "compiler:Languages\Arabic.isl"
Name: "bulgarian"; MessagesFile: "compiler:Languages\Bulgarian.isl"
Name: "czech"; MessagesFile: "compiler:Languages\Czech.isl"
Name: "danish"; MessagesFile: "compiler:Languages\Danish.isl"
Name: "dutch"; MessagesFile: "compiler:Languages\Dutch.isl"
Name: "finnish"; MessagesFile: "compiler:Languages\Finnish.isl"
Name: "french"; MessagesFile: "compiler:Languages\French.isl"
Name: "german"; MessagesFile: "compiler:Languages\German.isl"
Name: "hebrew"; MessagesFile: "compiler:Languages\Hebrew.isl"
Name: "hungarian"; MessagesFile: "compiler:Languages\Hungarian.isl"
Name: "italian"; MessagesFile: "compiler:Languages\Italian.isl"
Name: "japanese"; MessagesFile: "compiler:Languages\Japanese.isl"
Name: "korean"; MessagesFile: "compiler:Languages\Korean.isl"
Name: "norwegian"; MessagesFile: "compiler:Languages\Norwegian.isl"
Name: "polish"; MessagesFile: "compiler:Languages\Polish.isl"
Name: "portuguese"; MessagesFile: "compiler:Languages\Portuguese.isl"
Name: "brazilianportuguese"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"
Name: "russian"; MessagesFile: "compiler:Languages\Russian.isl"
Name: "slovak"; MessagesFile: "compiler:Languages\Slovak.isl"
Name: "slovenian"; MessagesFile: "compiler:Languages\Slovenian.isl"
Name: "spanish"; MessagesFile: "compiler:Languages\Spanish.isl"
Name: "swedish"; MessagesFile: "compiler:Languages\Swedish.isl"
Name: "thai"; MessagesFile: "compiler:Languages\Thai.isl"
Name: "turkish"; MessagesFile: "compiler:Languages\Turkish.isl"
Name: "ukrainian"; MessagesFile: "compiler:Languages\Ukrainian.isl"

[CustomMessages]
english.TasksGroupBehavior=Behavior:
english.TasksGroupAdditional=Additional:
english.TaskAutostart=Start IconNest when I log in
english.TaskDesktopIcon=Create a desktop shortcut
english.RunLaunch=Launch IconNest
korean.TasksGroupBehavior=동작:
korean.TasksGroupAdditional=추가:
korean.TaskAutostart=로그인 시 IconNest 자동 실행
korean.TaskDesktopIcon=바탕화면 바로 가기 추가
korean.RunLaunch=IconNest 실행
japanese.TasksGroupBehavior=動作:
japanese.TasksGroupAdditional=追加:
japanese.TaskAutostart=ログオン時に IconNest を自動実行
japanese.TaskDesktopIcon=デスクトップにショートカットを作成
japanese.RunLaunch=IconNest を実行
spanish.TasksGroupBehavior=Comportamiento:
spanish.TasksGroupAdditional=Adicional:
spanish.TaskAutostart=Iniciar IconNest al iniciar sesión
spanish.TaskDesktopIcon=Crear acceso directo en el escritorio
spanish.RunLaunch=Ejecutar IconNest
french.TasksGroupBehavior=Comportement :
french.TasksGroupAdditional=Supplément :
french.TaskAutostart=Démarrer IconNest à la session
french.TaskDesktopIcon=Créer une icône sur le bureau
french.RunLaunch=Lancer IconNest
german.TasksGroupBehavior=Verhalten:
german.TasksGroupAdditional=Zusätzlich:
german.TaskAutostart=IconNest bei Anmeldung starten
german.TaskDesktopIcon=Desktopverknüpfung erstellen
german.RunLaunch=IconNest starten
italian.TasksGroupBehavior=Comportamento:
italian.TasksGroupAdditional=Aggiuntive:
italian.TaskAutostart=Avvia IconNest all'accesso
italian.TaskDesktopIcon=Crea collegamento sul desktop
italian.RunLaunch=Avvia IconNest
portuguese.TasksGroupBehavior=Comportamento:
portuguese.TasksGroupAdditional=Adicionais:
portuguese.TaskAutostart=Iniciar IconNest ao iniciar sessão
portuguese.TaskDesktopIcon=Criar atalho no ambiente de trabalho
portuguese.RunLaunch=Executar IconNest
brazilianportuguese.TasksGroupBehavior=Comportamento:
brazilianportuguese.TasksGroupAdditional=Adicionais:
brazilianportuguese.TaskAutostart=Iniciar o IconNest ao fazer logon
brazilianportuguese.TaskDesktopIcon=Criar atalho na área de trabalho
brazilianportuguese.RunLaunch=Executar o IconNest
russian.TasksGroupBehavior=Поведение:
russian.TasksGroupAdditional=Дополнительно:
russian.TaskAutostart=Запускать IconNest при входе
russian.TaskDesktopIcon=Создать ярлык на рабочем столе
russian.RunLaunch=Запустить IconNest
ukrainian.TasksGroupBehavior=Поведінка:
ukrainian.TasksGroupAdditional=Додатково:
ukrainian.TaskAutostart=Запускати IconNest при вході
ukrainian.TaskDesktopIcon=Створити ярлик на робочому столі
ukrainian.RunLaunch=Запустити IconNest
dutch.TasksGroupBehavior=Gedrag:
dutch.TasksGroupAdditional=Extra:
dutch.TaskAutostart=IconNest starten bij aanmelden
dutch.TaskDesktopIcon=Bureaubladsnelkoppeling maken
dutch.RunLaunch=IconNest starten
polish.TasksGroupBehavior=Zachowanie:
polish.TasksGroupAdditional=Dodatkowe:
polish.TaskAutostart=Uruchamiaj IconNest przy logowaniu
polish.TaskDesktopIcon=Utwórz skrót na pulpicie
polish.RunLaunch=Uruchom IconNest
turkish.TasksGroupBehavior=Davranış:
turkish.TasksGroupAdditional=Ekstra:
turkish.TaskAutostart=Oturum açıldığında IconNest'i başlat
turkish.TaskDesktopIcon=Masaüstü kısayolu oluştur
turkish.RunLaunch=IconNest'i başlat
swedish.TasksGroupBehavior=Beteende:
swedish.TasksGroupAdditional=Ytterligare:
swedish.TaskAutostart=Starta IconNest vid inloggning
swedish.TaskDesktopIcon=Skapa genväg på skrivbordet
swedish.RunLaunch=Kör IconNest
danish.TasksGroupBehavior=Adfærd:
danish.TasksGroupAdditional=Yderligere:
danish.TaskAutostart=Start IconNest ved login
danish.TaskDesktopIcon=Opret skrivebordsgenvej
danish.RunLaunch=Kør IconNest
norwegian.TasksGroupBehavior=Oppførsel:
norwegian.TasksGroupAdditional=Tillegg:
norwegian.TaskAutostart=Start IconNest ved innlogging
norwegian.TaskDesktopIcon=Opprett skrivebordssnarvei
norwegian.RunLaunch=Kjør IconNest
finnish.TasksGroupBehavior=Toiminta:
finnish.TasksGroupAdditional=Lisää:
finnish.TaskAutostart=Käynnistä IconNest kirjautuessa
finnish.TaskDesktopIcon=Luo työpöytälinkki
finnish.RunLaunch=Käynnistä IconNest
czech.TasksGroupBehavior=Chování:
czech.TasksGroupAdditional=Doplňky:
czech.TaskAutostart=Spouštět IconNest při přihlášení
czech.TaskDesktopIcon=Vytvořit odkaz na ploše
czech.RunLaunch=Spustit IconNest
slovak.TasksGroupBehavior=Správanie:
slovak.TasksGroupAdditional=Doplnky:
slovak.TaskAutostart=Spúšťať IconNest pri prihlásení
slovak.TaskDesktopIcon=Vytvoriť odkaz na ploche
slovak.RunLaunch=Spustiť IconNest
hungarian.TasksGroupBehavior=Működés:
hungarian.TasksGroupAdditional=Egyéb:
hungarian.TaskAutostart=IconNest indítása bejelentkezéskor
hungarian.TaskDesktopIcon=Asztali parancsikon létrehozása
hungarian.RunLaunch=IconNest indítása
bulgarian.TasksGroupBehavior=Поведение:
bulgarian.TasksGroupAdditional=Допълнителни:
bulgarian.TaskAutostart=Стартирай IconNest при влизане
bulgarian.TaskDesktopIcon=Създай препратка на работния плот
bulgarian.RunLaunch=Стартирай IconNest
arabic.TasksGroupBehavior=السلوك:
arabic.TasksGroupAdditional=إضافات:
arabic.TaskAutostart=تشغيل IconNest عند تسجيل الدخول
arabic.TaskDesktopIcon=إنشاء اختصار على سطح المكتب
arabic.RunLaunch=تشغيل IconNest
hebrew.TasksGroupBehavior=התנהגות:
hebrew.TasksGroupAdditional=תוספות:
hebrew.TaskAutostart=הרץ את IconNest בכניסה למערכת
hebrew.TaskDesktopIcon=צור קיצור דרך בשולחן העבודה
hebrew.RunLaunch=הרץ את IconNest
thai.TasksGroupBehavior=พฤติกรรม:
thai.TasksGroupAdditional=เพิ่มเติม:
thai.TaskAutostart=เริ่ม IconNest เมื่อเข้าสู่ระบบ
thai.TaskDesktopIcon=สร้างทางลัดบนเดสก์ท็อป
thai.RunLaunch=รัน IconNest
slovenian.TasksGroupBehavior=Vedenje:
slovenian.TasksGroupAdditional=Dodatno:
slovenian.TaskAutostart=Zaženi IconNest ob prijavi
slovenian.TaskDesktopIcon=Ustvari bližnjico na namizju
slovenian.RunLaunch=Zaženi IconNest

[Tasks]
Name: "autostart"; Description: "{cm:TaskAutostart}"; GroupDescription: "{cm:TasksGroupBehavior}"; Flags: unchecked
Name: "desktopicon"; Description: "{cm:TaskDesktopIcon}"; GroupDescription: "{cm:TasksGroupAdditional}"

[Files]
Source: "..\dist\{#MyAppName}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{group}\Uninstall {#MyAppName}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Registry]
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; \
    ValueType: string; ValueName: "{#MyAppName}"; \
    ValueData: """{app}\{#MyAppExeName}"" --tray"; Flags: uninsdeletevalue; Tasks: autostart

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:RunLaunch}"; Flags: nowait postinstall skipifsilent

[UninstallRun]
Filename: "taskkill.exe"; Parameters: "/IM {#MyAppExeName} /F"; Flags: runhidden; RunOnceId: "Kill{#MyAppName}"
