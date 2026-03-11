# Container image for the React/Vite frontend service.
FROM node:20-alpine

WORKDIR /app

COPY package.json .
# Install frontend dependencies before copying the full source tree.
RUN npm install

COPY . .

# Vite serves the app on port 3000 in this project.
EXPOSE 3000

CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0", "--port", "3000"]
