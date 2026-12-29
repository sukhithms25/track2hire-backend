require('dotenv').config();

const nodemailer = require('nodemailer');

async function testEmail() {
  try {
    console.log('Testing Gmail SMTP connection...');

    const transporter = nodemailer.createTransport({
      host: process.env.EMAIL_HOST,
      port: Number(process.env.EMAIL_PORT) || 587,
      secure: Number(process.env.EMAIL_PORT) === 465,
      auth: {
        user: process.env.EMAIL_USER,
        pass: process.env.EMAIL_PASS,
      },
    });

    // Verify SMTP connection and authentication
    await transporter.verify();

    console.log('SUCCESS: SMTP connection verified.');

    // Send an actual test email
    const info = await transporter.sendMail({
      from: `"Track2Hire Test" <${process.env.EMAIL_USER}>`,
      to: process.env.EMAIL_USER,
      subject: 'Track2Hire - Email Configuration Test',
      text: 'Congratulations! Your Track2Hire email service is working.',
      html: '<h2>Email Configuration Successful!</h2><p>Your Track2Hire email service is working correctly.</p>',
    });

    console.log('SUCCESS: Test email sent.');
    console.log('Message ID:', info.messageId);

  } catch (error) {
    console.error('EMAIL TEST FAILED:', error.message);
  }
}

testEmail();