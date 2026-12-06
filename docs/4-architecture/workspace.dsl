workspace "Bike Rental" "C4 architecture model for the Bike Rental system." {

    model {
        customer = person "Customer" "Browses available bicycles, rents and returns bicycles."
        rentalOperator = person "Operator" "Manages rentals and bicycle availability."

        bikeRental = softwareSystem "Bike Rental System" "Allows customers to browse, rent and return bicycles." {
            webApp = container "Web App" "Provides the user interface for customers and operators." "HTML, CSS, JavaScript"

            api = container "API" "Handles rental requests, checks bicycle availability and coordinates payments." "Python"

            rentalDatabase = container "Database" "Stores customer, operator, bicycle, rental and payment data." "SQLite" "Database"
        }

        paymentProvider = softwareSystem "Payment Provider" "Processes rental payments." "External"

        customer -> bikeRental "Browses available bicycles, rents and returns bicycles"
        rentalOperator -> bikeRental "Manages rentals and bicycle availability"
        bikeRental -> paymentProvider "Requests payment processing"

        customer -> webApp "Uses the web interface"
        rentalOperator -> webApp "Uses the management interface"
        webApp -> api "Sends requests" "HTTPS/JSON"
        api -> rentalDatabase "Reads and writes data" "SQL"
        api -> paymentProvider "Sends payment requests and receives confirmations" "HTTPS/JSON"
    }

    views {
        systemContext bikeRental "context" {
            include *
            autoLayout tb
        }

        container bikeRental "containers" {
            include *
            autoLayout tb
        }

        styles {
            element "Person" {
                shape person
                background #08427b
                color #ffffff
            }

            element "Software System" {
                background #1168bd
                color #ffffff
            }

            element "Container" {
                background #438dd5
                color #ffffff
            }

            element "Database" {
                shape cylinder
            }

            element "External" {
                background #999999
                color #ffffff
            }
        }
    }
}
