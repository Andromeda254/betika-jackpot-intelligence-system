#!/usr/bin/env node

/**
 * Test script to verify crawler uses environment variables instead of hardcoded credentials
 */

require('dotenv').config();

console.log('🔐 CREDENTIAL SECURITY TEST');
console.log('==========================');

// Test 1: Check if .env file exists and is readable
const fs = require('fs');
if (fs.existsSync('.env')) {
    console.log('✅ .env file exists');
    const envContent = fs.readFileSync('.env', 'utf8');
    if (envContent.includes('BETIKA_USERNAME') && envContent.includes('BETIKA_PASSWORD')) {
        console.log('✅ .env file contains required credentials');
    } else {
        console.log('❌ .env file missing required credentials');
    }
} else {
    console.log('❌ .env file not found');
}

// Test 2: Check environment variable loading
console.log('\n📋 Environment Variables:');
console.log('BETIKA_USERNAME:', process.env.BETIKA_USERNAME ? '✓ Loaded' : '✗ Missing');
console.log('BETIKA_PASSWORD:', process.env.BETIKA_PASSWORD ? '✓ Loaded' : '✗ Missing');

// Test 3: Verify no hardcoded credentials in crawler
console.log('\n🔍 Checking for hardcoded credentials...');
const crawlerContent = fs.readFileSync('enhanced_jackpot_crawler.js', 'utf8');

// Check for hardcoded usernames/passwords
const hardcodedPatterns = [
    /username\s*=\s*['"][^'"]+['"]/gi,
    /password\s*=\s*['"][^'"]+['"]/gi,
    /login\s*=\s*['"][^'"]+['"]/gi,
    /credential\s*=\s*['"][^'"]+['"]/gi
];

let foundHardcoded = false;
hardcodedPatterns.forEach(pattern => {
    const matches = crawlerContent.match(pattern);
    if (matches) {
        matches.forEach(match => {
            // Skip if it's using environment variables
            if (!match.includes('process.env')) {
                console.log('❌ Potential hardcoded credential found:', match);
                foundHardcoded = true;
            }
        });
    }
});

if (!foundHardcoded) {
    console.log('✅ No hardcoded credentials detected');
}

// Test 4: Verify environment variable usage
console.log('\n🔧 Environment Variable Usage:');
if (crawlerContent.includes('process.env.BETIKA_USERNAME')) {
    console.log('✅ Crawler uses process.env.BETIKA_USERNAME');
} else {
    console.log('❌ Crawler does not use process.env.BETIKA_USERNAME');
}

if (crawlerContent.includes('process.env.BETIKA_PASSWORD')) {
    console.log('✅ Crawler uses process.env.BETIKA_PASSWORD');
} else {
    console.log('❌ Crawler does not use process.env.BETIKA_PASSWORD');
}

if (crawlerContent.includes('require(\'dotenv\').config()')) {
    console.log('✅ Crawler loads dotenv configuration');
} else {
    console.log('❌ Crawler does not load dotenv configuration');
}

// Test 5: Verify credential validation
console.log('\n🛡️ Credential Validation:');
if (crawlerContent.includes('if (!this.username || !this.password)')) {
    console.log('✅ Crawler validates credentials before use');
} else {
    console.log('❌ Crawler does not validate credentials');
}

// Test 6: Check for credential exposure in logs
console.log('\n📝 Logging Security:');
if (crawlerContent.includes('this.username ? \'✓ Loaded\' : \'✗ Missing\'')) {
    console.log('✅ Username logging is secure (shows status only)');
} else {
    console.log('⚠️ Username logging may expose credentials');
}

if (crawlerContent.includes('this.password ? \'✓ Loaded\' : \'✗ Missing\'')) {
    console.log('✅ Password logging is secure (shows status only)');
} else {
    console.log('⚠️ Password logging may expose credentials');
}

// Final security assessment
console.log('\n🎯 SECURITY ASSESSMENT:');
const securityScore = [
    fs.existsSync('.env'),
    process.env.BETIKA_USERNAME && process.env.BETIKA_PASSWORD,
    !foundHardcoded,
    crawlerContent.includes('process.env.BETIKA_USERNAME'),
    crawlerContent.includes('process.env.BETIKA_PASSWORD'),
    crawlerContent.includes('require(\'dotenv\').config()'),
    crawlerContent.includes('if (!this.username || !this.password)')
].filter(Boolean).length;

console.log(`Security Score: ${securityScore}/7`);

if (securityScore >= 6) {
    console.log('✅ EXCELLENT: Crawler is properly configured for secure credential handling');
} else if (securityScore >= 4) {
    console.log('⚠️ GOOD: Crawler mostly secure but has some issues');
} else {
    console.log('❌ POOR: Crawler has significant security issues');
}

console.log('\n🔐 RECOMMENDATIONS:');
console.log('1. Always use .env file for credentials');
console.log('2. Never commit .env file to version control');
console.log('3. Use environment variables in production');
console.log('4. Validate credentials before use');
console.log('5. Avoid logging actual credential values');

console.log('\n✅ Credential security test completed');







