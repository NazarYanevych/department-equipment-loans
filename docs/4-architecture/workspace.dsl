workspace "Department Equipment Loans" "Manage lending department equipment to students: browse, request, decide, return." {

    model {
        student = person "Student" "Browses available equipment and requests loans"
        labAssistant = person "Lab Assistant" "Reviews loan requests and records equipment returns"

        equipmentLoans = softwareSystem "Department Equipment Loans" "Equipment catalog, loan requests and approvals for one department" {
            webApp = container "Web App" "Pages for students and lab assistants" "HTML, JavaScript" "Browser"
            api = container "API" "Business rules and the REST API" "Python"
            database = container "Database" "Equipment, loans, people, e-mails to send" "SQLite" "Database"
        }

        emailService = softwareSystem "E-mail Service" "Delivers notifications" "External"

        student -> webApp "Browses equipment and requests loans with"
        labAssistant -> webApp "Decides on loans and records returns with"
        webApp -> api "Calls" "JSON/HTTP"
        api -> database "Reads and writes" "SQL"
        api -> emailService "Sends notifications through" "SMTP"
    }

    views {
        systemContext equipmentLoans "context" {
            include *
            autolayout tb
        }
        container equipmentLoans "containers" {
            include *
            autolayout tb
        }
        styles {
            element "Person" {
                shape Person
                background #08427b
                color #ffffff
            }
            element "Software System" {
                background #1168bd
                color #ffffff
            }
            element "External" {
                background #8a8a8a
                color #ffffff
            }
            element "Container" {
                background #438dd5
                color #ffffff
            }
            element "Database" {
                shape Cylinder
            }
            element "Browser" {
                shape WebBrowser
            }
        }
    }
}
