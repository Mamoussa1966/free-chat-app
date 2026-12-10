plugins {
    id("com.android.application")
}

android {
    namespace = "com.mamoussa.aicouncil.tlsprobe"
    compileSdk = 35

    defaultConfig {
        applicationId = "com.mamoussa.aicouncil.tlsprobe"
        minSdk = 23
        targetSdk = 28
        versionCode = 1
        versionName = "1.0"
    }

    buildTypes {
        debug {
            isDebuggable = true
        }
    }
}
