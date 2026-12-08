plugins {
    id("com.android.application")
}

val appVersionCode = providers.gradleProperty("appVersionCode").orElse("1").get().toInt()
val appVersionName = providers.gradleProperty("appVersionName").orElse("1.0.0").get()

android {
    namespace = "com.mamoussa.aicouncil"
    compileSdk = 35

    defaultConfig {
        applicationId = "com.mamoussa.aicouncil"
        minSdk = 23
        targetSdk = 34
        versionCode = appVersionCode
        versionName = appVersionName
    }

    buildTypes {
        debug {
            applicationIdSuffix = ""
            versionNameSuffix = ""
        }
    }

    lint {
        abortOnError = true
        checkReleaseBuilds = false
    }
}
